# SPDX-License-Identifier: AGPL-3.0-only
"""Publish the Codex review gate for current PR heads using GitHub.com APIs."""

from datetime import datetime
import json
import os
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener


CONTEXT = "codex-review"
REST_BOT = "chatgpt-codex-connector[bot]"
REST_BOT_ID = 199175422
GRAPHQL_BOT = "chatgpt-codex-connector"
SHA = re.compile(r"[0-9a-f]{40}")
MARKER = re.compile(r"<!--\s*codex-review-state:v1\s+(.*?)\s*-->", re.DOTALL)
SECURITY_MARKER = re.compile(
    r"<!--\s*codex-security-review:v1\s+(.*?)\s*-->", re.DOTALL
)
RECEIPT = "<!-- codex-review-receipt:v1 -->"
REVIEWED_COMMIT = re.compile(
    r"^\*\*Reviewed commit:\*\* `([0-9a-f]{7,40})`\s*$", re.MULTILINE
)
CLEAN_PREFIX = r"(?:Codex Review: )?(?:Didn['’]t find any major issues\.|LGTM\b[.!]?)"
CLEAN_LOOKING = re.compile(CLEAN_PREFIX, re.IGNORECASE)
CLEAN_TEXT = re.compile(
    CLEAN_PREFIX + r"(?: (?:"
    r":(?:\+1|rocket|tada):|Already looking forward to the next diff\.|Another round soon, please!|"
    r"Can['’]t wait for the next one!|Chef['’]s kiss\.|Hooray!|Keep it up!|Keep them coming!|"
    r"More of your lovely PRs please\.|Bravo\.|Nice work!|Swish!|You['’]re on a roll\.))?",
    re.IGNORECASE,
)
SECURITY_CLEAN = (
    "Security review completed. No security issues were found in this pull request."
)
THREAD_QUERY = """
query ($owner: String!, $repo: String!, $number: Int!, $cursor: String) {
  repository(owner: $owner, name: $repo) {
    pullRequest(number: $number) {
      reviewThreads(first: 100, after: $cursor) {
        pageInfo { hasNextPage endCursor }
        nodes { isResolved comments(first: 1) { nodes { author { login __typename } } } }
      }
    }
  }
}
"""


class GateError(ValueError):
    """An error with a diagnostic safe to log in GitHub Actions."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # Do not send the caller credential to another endpoint.


def number(value):
    if type(value) is not int or value < 1:
        raise GateError("invalid PR number")
    return value


def head_sha(pr):
    sha = pr["head"]["sha"]
    if not isinstance(sha, str) or not SHA.fullmatch(sha):
        raise GateError("invalid PR head SHA")
    return sha


def is_codex(user):
    return bool(user and user.get("login") == REST_BOT and user.get("type") == "Bot")


def reaction_is_codex(user):
    # GitHub's reactions endpoint also serializes this Bot as type User.
    # That representation must match the verified immutable GitHub account ID.
    return is_codex(user) or bool(
        user
        and user.get("login") == REST_BOT
        and user.get("type") == "User"
        and user.get("id") == REST_BOT_ID
    )


def state_comment(comments):
    candidates = (
        c
        for c in comments
        if is_codex(c.get("user")) and "codex-review-state" in c["body"]
    )
    return max(candidates, key=lambda c: (c["updated_at"], c["id"]), default=None)


def latest_state(comments):
    comment = state_comment(comments)
    return parse_state(comment["body"]) if comment is not None else None


def parse_state(body):
    # Never fall back to an older marker when the newest is malformed or unknown.
    matches = MARKER.findall(body)
    if len(matches) != 1 or body.count("codex-review-state") != 1:
        return None
    try:
        state = json.loads(matches[0], object_pairs_hook=unique_object)
    except ValueError:
        return None
    return state if isinstance(state, dict) else None


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate keys in Codex state")
    return result


def review_status(review, sha, label):
    if not isinstance(review, dict) or review.get("commit_sha") != sha:
        return "pending", f"Waiting for {label} review on this head"
    status = review.get("status")
    unresolved = review.get("has_unresolved_findings", "missing")
    findings = review.get("has_any_findings", "missing")
    nullable_running = status == "running" and findings is None and unresolved is None
    valid_flags = (
        type(unresolved) is bool
        and type(findings) is bool
        and (not unresolved or findings)
    )
    if not (valid_flags or nullable_running):
        return "pending", f"Invalid {label} review state"
    if unresolved:
        return "failure", f"Unresolved Codex {label} findings"
    if status == "failed":
        return "failure", f"Codex {label} review failed"
    if status == "running":
        return "pending", f"Codex {label} review running"
    if status != "completed":
        return "pending", f"Waiting for completed {label} review"
    return "success", ""


def thread_status(threads):
    unknown_author = False
    for thread in threads:
        if thread["isResolved"] is True:
            continue
        if thread["isResolved"] is not False:
            raise GateError("invalid review thread resolution")
        comments = thread["comments"]["nodes"]
        # A thread's author is the author of its opening comment, not a reply.
        author = comments[0]["author"] if comments else None
        if not author:
            unknown_author = True
        elif (
            author["login"] in (GRAPHQL_BOT, REST_BOT) and author["__typename"] == "Bot"
        ):
            return "failure", "Unresolved Codex review thread"
    if unknown_author:
        return "pending", "Could not identify an unresolved thread author"
    return "success", ""


def timestamp(value):
    if not isinstance(value, str) or not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z", value
    ):
        raise GateError("missing or invalid GitHub timestamp")
    return datetime.fromisoformat(value)


def security_marker_valid(body, sha, repo, pr_number):
    matches = SECURITY_MARKER.findall(body)
    if len(matches) != 1 or body.count("codex-security-review") != 1:
        return False
    try:
        marker = json.loads(matches[0], object_pairs_hook=unique_object)
    except ValueError:
        return False
    keys = {
        "blockingSeverityThreshold",
        "headSha",
        "mergeGateEnabled",
        "pullRequestNumber",
        "repository",
        "status",
    }
    return (
        isinstance(marker, dict)
        and set(marker) == keys
        and isinstance(marker["blockingSeverityThreshold"], str)
        and type(marker["mergeGateEnabled"]) is bool
        and type(marker["pullRequestNumber"]) is int
        and marker["pullRequestNumber"] == pr_number
        and isinstance(repo, str)
        and marker["repository"] == repo
        and marker["headSha"] == sha
        and marker["status"] == "completed"
    )


def state_decision(comments, sha, repo=None, pr_number=None):
    """Return the legacy state verdict, its evidence time, and fallback eligibility."""
    marker = state_comment(comments)
    pending = ("pending", "Waiting for valid Codex review state")
    if marker is None:
        return ("pending", f"Waiting for security review on {sha[:7]}"), None, True
    state = parse_state(marker["body"])
    if state is None:
        return pending, None, False
    security = state.get("security_review")
    security_result = review_status(security, sha, "security")
    if isinstance(security, dict) and security.get("commit_sha") == sha:
        findings = security.get("has_any_findings", "missing")
        unresolved = security.get("has_unresolved_findings", "missing")
        clean_flags = (findings is None and unresolved is None) or (
            findings is False and unresolved is False
        )
        if not clean_flags and security_result[0] == "success":
            security_result = ("pending", "Invalid security review state")
        if clean_flags and security.get("status") == "completed":
            has_marker = "codex-security-review" in marker["body"]
            valid_marker = security_marker_valid(marker["body"], sha, repo, pr_number)
            receipt = any(
                is_codex(c.get("user"))
                and security_receipt_on_head(c.get("body", ""), sha)
                for c in comments
            )
            if valid_marker or (not has_marker and receipt):
                security_result = ("success", "")
            else:
                security_result = ("pending", "Invalid security review evidence")
    checks = [review_status(state.get("code_review"), sha, "code"), security_result]
    for blocking in ("failure", "pending"):
        for result in checks:
            if result[0] == blocking:
                if (
                    result[0] == "pending"
                    and result == checks[1]
                    and (
                        not isinstance(security, dict)
                        or security.get("status") != "running"
                    )
                ):
                    return (
                        ("pending", f"Waiting for security review on {sha[:7]}"),
                        None,
                        False,
                    )
                return result, None, False
    return (
        ("success", "Codex review complete; no unresolved findings"),
        timestamp(marker["updated_at"]),
        False,
    )


def body_signal(body, sha):
    """Classify structured clean code/security receipts or standalone clean text."""
    body = body.strip()
    if not body:
        return "empty"
    if body.startswith(RECEIPT):
        lines = body.removeprefix(RECEIPT).strip().splitlines()
        commits = REVIEWED_COMMIT.findall(body)
        claims_clean = bool(lines and CLEAN_TEXT.fullmatch(lines[0]))
        if lines and not claims_clean and CLEAN_LOOKING.match(lines[0]):
            return "unknown"
        security_clean = bool(
            lines and "Codex Security Review" in lines[0] and SECURITY_CLEAN in lines
        )
        if claims_clean or security_clean:
            if len(commits) != 1:
                return "unknown"  # An incomplete receipt must not unblock approval.
            if security_clean or not sha.startswith(commits[0]):
                return "neutral"
            # The clean code receipt has exactly a summary and commit, then
            # optional standard help. Do not ignore unexpected report text.
            content = [line for line in lines[1:] if line.strip()]
            tail = content[1:]
            if (
                not content
                or not REVIEWED_COMMIT.fullmatch(content[0])
                or (
                    tail
                    and (
                        not tail[0].startswith("<details> <summary>")
                        or "About Codex in GitHub" not in tail[0]
                        or tail[-1] != "</details>"
                    )
                )
            ):
                return "unknown"
            return "approval"
    elif CLEAN_TEXT.fullmatch(body):
        return "approval"
    elif CLEAN_LOOKING.match(body):
        return "unknown"
    # Do not infer approval from a substring of a longer findings report.
    return "finding"


def security_receipt_on_head(body, sha):
    lines = [line for line in body.strip().splitlines() if line.strip()]
    if (
        len(lines) < 4
        or lines[0] != RECEIPT
        or not lines[1].startswith("### 🛡️ Codex Security Review")
        or lines[2] != SECURITY_CLEAN
    ):
        return False
    match = REVIEWED_COMMIT.fullmatch(lines[3])
    if not match or not sha.startswith(match.group(1)):
        return False
    tail = lines[4:]
    return not tail or (
        tail[0].startswith("<details> <summary>")
        and "About Codex in GitHub" in tail[0]
        and tail[-1] == "</details>"
    )


def extra_signals(sha, comments, reactions, reviews):
    approvals, blockers = [], []
    for reaction in reactions:
        if not reaction_is_codex(reaction.get("user")):
            continue
        if reaction["content"] == "+1":
            approvals.append((timestamp(reaction["created_at"]), "PR reaction"))
        elif reaction["content"] == "eyes":
            blockers.append((timestamp(reaction["created_at"]), "pending"))
    for comment in comments:
        if not is_codex(comment.get("user")) or "codex-review-state" in comment["body"]:
            continue
        signal = body_signal(comment["body"], sha)
        if signal == "approval":
            # An edit after a push must not make an older approval current.
            approvals.append((timestamp(comment["created_at"]), "PR comment"))
        elif signal in ("finding", "unknown"):
            blockers.append(
                (
                    timestamp(comment["updated_at"]),
                    "failure" if signal == "finding" else "unknown",
                )
            )
    for review in reviews:
        if not is_codex(review.get("user")) or review["state"] == "DISMISSED":
            continue
        state = review["state"]
        if state == "PENDING":
            if not review.get("commit_id") or review["commit_id"] == sha:
                blockers.append((None, "pending"))
            continue
        signal = body_signal(review.get("body") or "", sha)
        if state == "CHANGES_REQUESTED" or signal == "finding":
            blockers.append((timestamp(review["submitted_at"]), "failure"))
        elif signal == "unknown":
            blockers.append((timestamp(review["submitted_at"]), "unknown"))
        elif (
            state in ("APPROVED", "COMMENTED")
            and review.get("commit_id") == sha
            and (signal == "approval" or (state == "APPROVED" and signal == "empty"))
        ):
            approvals.append((timestamp(review["submitted_at"]), "PR review"))
        elif state not in ("APPROVED", "COMMENTED") or signal == "empty":
            # A blank COMMENTED review may be a batch of inline suggestions.
            blockers.append((timestamp(review["submitted_at"]), "failure"))
    return approvals, blockers


def evaluate(pr, comments=(), threads=(), *, reactions=(), reviews=(), head_at=None):
    comments = tuple(comments)
    sha = head_sha(pr)
    thread = thread_status(threads)
    repo = (pr.get("base", {}).get("repo") or {}).get("full_name")
    state, approved_at, fallback = state_decision(
        comments, sha, repo, number(pr["number"])
    )
    if thread[0] == "failure" or state[0] == "failure":
        return thread if thread[0] == "failure" else state
    if thread[0] != "success":
        return thread
    if not fallback and approved_at is None:
        return state

    approvals, blockers = extra_signals(sha, comments, reactions, reviews)
    if fallback:
        security_receipt = any(
            is_codex(c.get("user")) and security_receipt_on_head(c.get("body", ""), sha)
            for c in comments
        )
        if not security_receipt:
            return state
    result = state
    if head_at is not None:
        # Do not accept an approval from before the PR was opened, including
        # on a pre-existing branch. Strictly newer handles same-second races.
        floor = max(head_at, timestamp(pr["created_at"]))
        for at, source in sorted(approvals, reverse=True):
            if at > floor and (approved_at is None or at > approved_at):
                approved_at = at
                result = "success", f"Codex approval on current head ({source})"
                break
    if fallback and approved_at is not None:
        marker = state_comment(comments)
        if marker is not None:
            old_state = parse_state(marker["body"])
            for kind in ("code_review", "security_review"):
                report = old_state.get(kind)
                if isinstance(report, dict):
                    at = timestamp(marker["updated_at"])
                    if (
                        report.get("has_unresolved_findings") is True
                        or report.get("status") == "failed"
                    ):
                        blockers.append((at, "failure"))
                    elif report.get("status") != "completed":
                        blockers.append((at, "pending"))
    if approved_at is None:
        # Even without a verified head time, known current-head findings are
        # handled above by state/threads. Unbound signals cannot prove success.
        return result
    newer = {status for at, status in blockers if at is None or at >= approved_at}
    if "failure" in newer:
        return "failure", "Newer or simultaneous Codex findings or unrecognized review"
    if "pending" in newer:
        return "pending", "Codex review is still running"
    if "unknown" in newer:
        return "pending", "Could not verify newer Codex approval text"
    return result


def inspect_pr(api, pr):
    n, sha = number(pr["number"]), head_sha(pr)
    comments, threads = tuple(api.comments(n)), tuple(api.threads(n))
    repo = (pr.get("base", {}).get("repo") or {}).get("full_name")
    state, _, fallback = state_decision(comments, sha, repo, n)
    if thread_status(threads)[0] != "success" or (
        state[0] != "success" and not fallback
    ):
        return evaluate(pr, comments, threads)
    reactions, reviews = tuple(api.reactions(n)), tuple(api.reviews(n))
    head_at = None
    if fallback:
        approvals, _ = extra_signals(sha, comments, reactions, reviews)
        if approvals:
            head_at = api.head_activity_at(pr)
    return evaluate(
        pr, comments, threads, reactions=reactions, reviews=reviews, head_at=head_at
    )


class GitHub:
    def __init__(self, repo, token):
        if not isinstance(repo, str) or not re.fullmatch(
            r"[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+", repo
        ):
            raise GateError("invalid caller repository")
        owner, name = repo.split("/")
        if name in (".", ".."):
            raise GateError("invalid caller repository")
        self.owner, self.name = owner, name
        self.root = "/repos/" + repo
        self.token = token
        self.opener = build_opener(NoRedirect())

    def request(self, path, payload=None, *, authenticated=True):
        request = Request(
            "https://api.github.com" + path,
            data=None if payload is None else json.dumps(payload).encode("utf-8"),
            headers={
                "Accept": "application/vnd.github+json",
                "Content-Type": "application/json",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "kapanet-codex-review-gate",
            },
        )
        if authenticated:
            request.add_header("Authorization", f"Bearer {self.token}")
        try:
            with self.opener.open(request, timeout=15) as response:
                return json.load(response), response.headers.get("Link", "")
        except HTTPError as error:
            raise GateError(f"GitHub API HTTP {error.code}") from None
        except (URLError, TimeoutError, ValueError):
            raise GateError("GitHub API request or response failed") from None

    def pages(self, path):
        delimiter = "&" if "?" in path else "?"
        for page in range(1, 1001):
            rows, links = self.request(f"{path}{delimiter}per_page=100&page={page}")
            if not isinstance(rows, list):
                raise GateError("invalid GitHub REST page")
            yield from rows
            # Do not follow a URL supplied in a response with the token.
            if 'rel="next"' not in links:
                return
        raise GateError("GitHub REST pagination did not finish")

    def pulls(self):
        return self.pages(f"{self.root}/pulls?state=open&sort=created&direction=asc")

    def pull(self, pr_number):
        return self.request(f"{self.root}/pulls/{number(pr_number)}")[0]

    def comments(self, pr_number):
        return self.pages(f"{self.root}/issues/{number(pr_number)}/comments")

    def reactions(self, pr_number):
        return self.pages(f"{self.root}/issues/{number(pr_number)}/reactions")

    def reviews(self, pr_number):
        return self.pages(f"{self.root}/pulls/{number(pr_number)}/reviews")

    def head_activity_at(self, pr):
        head = pr["head"]
        repo = (head.get("repo") or {}).get("full_name")
        branch = head.get("ref")
        if (
            not isinstance(repo, str)
            or not re.fullmatch(r"[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+", repo)
            or repo.split("/")[1] in (".", "..")
            or not isinstance(branch, str)
            or not branch
        ):
            return None
        ref = "refs/heads/" + branch
        query = urlencode({"ref": ref, "direction": "desc", "per_page": 1})
        # Anonymous public contents access, including on forks. The latest
        # mutation must end at this SHA; never hunt for an older matching push.
        rows, _ = self.request(f"/repos/{repo}/activity?{query}", authenticated=False)
        if not isinstance(rows, list) or len(rows) > 1:
            raise GateError("invalid GitHub activity page")
        if rows and rows[0]["ref"] == ref and rows[0]["after"] == head_sha(pr):
            return timestamp(rows[0]["timestamp"])
        return None

    def threads(self, pr_number):
        variables = {
            "owner": self.owner,
            "repo": self.name,
            "number": number(pr_number),
            "cursor": None,
        }
        seen = set()
        for _ in range(1000):
            payload, _ = self.request(
                "/graphql", {"query": THREAD_QUERY, "variables": variables}
            )
            if payload.get("errors"):
                raise GateError("GitHub GraphQL returned errors")
            page = payload["data"]["repository"]["pullRequest"]["reviewThreads"]
            if not isinstance(page["nodes"], list):
                raise GateError("invalid GitHub thread page")
            yield from page["nodes"]
            info = page["pageInfo"]
            if info["hasNextPage"] is False:
                return
            cursor = info["endCursor"]
            if (
                info["hasNextPage"] is not True
                or not isinstance(cursor, str)
                or not cursor
                or cursor in seen
            ):
                raise GateError("invalid GitHub GraphQL cursor")
            seen.add(cursor)
            variables["cursor"] = cursor
        raise GateError("GitHub GraphQL pagination did not finish")

    def publish(self, sha, result):
        state, description = result
        # GitHub lists statuses in reverse chronological order. Avoid identical
        # writes from our issuer (the limit is 1000 statuses per SHA/context).
        for status in self.pages(f"{self.root}/commits/{sha}/statuses"):
            if status["context"].lower() == CONTEXT:
                issuer = (status.get("creator") or {}).get("login")
                if (
                    issuer == "github-actions[bot]"
                    and (status["state"], status["description"]) == result
                ):
                    return
                break
        self.request(
            f"{self.root}/statuses/{sha}",
            {"context": CONTEXT, "state": state, "description": description},
        )


def event_selection(event, payload):
    """Return (whether to evaluate, PR number or None for all open PRs)."""
    if event in ("schedule", "workflow_dispatch"):
        return True, None
    if event == "issue_comment":
        issue = payload["issue"]
        return (
            (True, number(issue["number"]))
            if issue.get("pull_request")
            else (False, None)
        )
    if event == "pull_request_target":
        return True, number(payload["pull_request"]["number"])
    raise GateError("unsupported GitHub event")


INPUT_ERRORS = (GateError, KeyError, TypeError, AttributeError, ValueError)


def run(api, selected):
    groups = {}
    for pr in api.pulls():
        groups.setdefault(head_sha(pr), {})[number(pr["number"])] = pr
    failed = False
    for sha, group in groups.items():
        if selected is not None and selected not in group:
            continue
        results = []
        active = []
        for pr_number, pr in group.items():
            try:
                result = inspect_pr(api, pr)
                current = api.pull(pr_number)
                if current["state"] != "open" or head_sha(current) != sha:
                    continue  # Never post a result for this PR's old head.
            except INPUT_ERRORS as error:
                failed = True
                diagnostic = (
                    str(error)
                    if isinstance(error, GateError)
                    else "invalid GitHub data"
                )
                print(f"PR #{pr_number}: {diagnostic}", file=sys.stderr)
                # If a success was written previously, try to revoke it.
                result = ("pending", "Could not verify Codex review evidence")
            active.append(pr_number)
            results.append(result)
        if not results:
            continue
        # GitHub commit statuses are not scoped to a PR. If open PRs share a
        # head, never let the cleanest PR (or Dependabot) unblock its siblings.
        result = min(
            results, key=lambda item: ("failure", "pending", "success").index(item[0])
        )
        if len(results) > 1 and result[0] != "success":
            result = (result[0], "Shared head: not all open PRs cleared the Codex gate")
        try:
            api.publish(sha, result)
            print(
                f"PR(s) {', '.join(map(str, active))} {sha[:12]}: {result[0]} - {result[1]}"
            )
        except INPUT_ERRORS as error:
            failed = True
            diagnostic = (
                str(error)
                if isinstance(error, GateError)
                else "invalid GitHub status data"
            )
            print(
                f"{sha[:12]}: could not publish {CONTEXT}: {diagnostic}",
                file=sys.stderr,
            )
    return int(failed)


def main():
    try:
        event = os.environ["GITHUB_EVENT_NAME"]
        payload = (
            {}
            if event in ("schedule", "workflow_dispatch")
            else json.loads(
                Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8")
            )
        )
        should_run, selected = event_selection(event, payload)
        if not should_run:
            return 0
        token = os.environ.get("GH_TOKEN")
        if not token:
            raise GateError("missing caller GITHUB_TOKEN")
        return run(GitHub(os.environ["GITHUB_REPOSITORY"], token), selected)
    except (*INPUT_ERRORS, OSError) as error:
        diagnostic = (
            str(error)
            if isinstance(error, GateError)
            else "invalid event or GitHub data"
        )
        print(f"{CONTEXT}: {diagnostic}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
