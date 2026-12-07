# SPDX-License-Identifier: GPL-3.0-only
"""Publish the Codex review gate for current PR heads using GitHub.com APIs."""
import json
import os
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener


CONTEXT = 'codex-review'
REST_BOT = 'chatgpt-codex-connector[bot]'
GRAPHQL_BOT = 'chatgpt-codex-connector'
DEPENDABOT = 'dependabot[bot]'
SHA = re.compile(r'[0-9a-f]{40}')
MARKER = re.compile(r'<!--\s*codex-review-state:v1\s+(.*?)\s*-->', re.DOTALL)
THREAD_QUERY = '''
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
'''


class GateError(ValueError):
    """An error with a diagnostic safe to log in GitHub Actions."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # Do not send the caller credential to another endpoint.


def number(value):
    if type(value) is not int or value < 1:
        raise GateError('invalid PR number')
    return value


def head_sha(pr):
    sha = pr['head']['sha']
    if not isinstance(sha, str) or not SHA.fullmatch(sha):
        raise GateError('invalid PR head SHA')
    return sha


def latest_state(comments):
    candidates = []
    for comment in comments:
        author = comment.get('user')
        if not author or author['login'] != REST_BOT or author['type'] != 'Bot':
            continue
        body = comment['body']
        if 'codex-review-state' in body:
            candidates.append((comment['updated_at'], comment['id'], body))
    if not candidates:
        return None
    # REST returns comments by ID, not by edit time. Never fall back to an
    # older clean marker when the newest candidate is malformed or unknown.
    body = max(candidates, key=lambda item: item[:2])[2]
    matches = MARKER.findall(body)
    if len(matches) != 1 or body.count('codex-review-state') != 1:
        return None
    try:
        state = json.loads(matches[0], object_pairs_hook=unique_object)
    except ValueError:
        return None
    return state if isinstance(state, dict) else None


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('duplicate keys in Codex state')
    return result


def review_status(review, sha, label):
    if not isinstance(review, dict) or review.get('commit_sha') != sha:
        return 'pending', f'Waiting for {label} review on this head'
    status = review.get('status')
    unresolved = review.get('has_unresolved_findings')
    findings = review.get('has_any_findings')
    if (label == 'security' and status == 'completed'
            and 'has_unresolved_findings' in review and 'has_any_findings' in review
            and unresolved is None and findings is None):
        return 'success', ''
    if type(unresolved) is not bool or type(findings) is not bool or (unresolved and not findings):
        return 'pending', f'Invalid {label} review state'
    if unresolved:
        return 'failure', f'Unresolved Codex {label} findings'
    if status == 'failed':
        return 'failure', f'Codex {label} review failed'
    if status != 'completed':
        return 'pending', f'Waiting for completed {label} review'
    return 'success', ''


def thread_status(threads):
    unknown_author = False
    for thread in threads:
        if thread['isResolved'] is True:
            continue
        if thread['isResolved'] is not False:
            raise GateError('invalid review thread resolution')
        comments = thread['comments']['nodes']
        # A thread's author is the author of its opening comment, not a reply.
        author = comments[0]['author'] if comments else None
        if not author:
            unknown_author = True
        elif author['login'] in (GRAPHQL_BOT, REST_BOT) and author['__typename'] == 'Bot':
            return 'failure', 'Unresolved Codex review thread'
    if unknown_author:
        return 'pending', 'Could not identify an unresolved thread author'
    return 'success', ''


def evaluate(pr, comments=(), threads=()):
    if pr['user']['login'] == DEPENDABOT and pr['user']['type'] == 'Bot':
        return 'success', 'Dependabot: Codex review not required'
    sha = head_sha(pr)
    checks = [thread_status(threads)]
    state = latest_state(comments)
    if state is None:
        checks.append(('pending', 'Waiting for valid Codex review state'))
    else:
        checks.append(review_status(state.get('code_review'), sha, 'code'))
        if 'security_review' in state:
            checks.append(review_status(state['security_review'], sha, 'security'))
    for blocking in ('failure', 'pending'):
        for result in checks:
            if result[0] == blocking:
                return result
    return 'success', 'Codex review complete; no unresolved findings'


class GitHub:
    def __init__(self, repo, token):
        if not isinstance(repo, str) or not re.fullmatch(r'[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+', repo):
            raise GateError('invalid caller repository')
        owner, name = repo.split('/')
        if name in ('.', '..'):
            raise GateError('invalid caller repository')
        self.owner, self.name = owner, name
        self.root = '/repos/' + repo
        self.token = token
        self.opener = build_opener(NoRedirect())

    def request(self, path, payload=None):
        request = Request('https://api.github.com' + path,
                          data=None if payload is None else json.dumps(payload).encode('utf-8'),
                          headers={'Authorization': f'Bearer {self.token}',
                                   'Accept': 'application/vnd.github+json',
                                   'Content-Type': 'application/json',
                                   'X-GitHub-Api-Version': '2022-11-28',
                                   'User-Agent': 'kapanet-codex-review-gate'})
        try:
            with self.opener.open(request, timeout=15) as response:
                return json.load(response), response.headers.get('Link', '')
        except HTTPError as error:
            raise GateError(f'GitHub API HTTP {error.code}') from None
        except (URLError, TimeoutError, ValueError):
            raise GateError('GitHub API request or response failed') from None

    def pages(self, path):
        delimiter = '&' if '?' in path else '?'
        for page in range(1, 1001):
            rows, links = self.request(f'{path}{delimiter}per_page=100&page={page}')
            if not isinstance(rows, list):
                raise GateError('invalid GitHub REST page')
            yield from rows
            # Do not follow a URL supplied in a response with the token.
            if 'rel="next"' not in links:
                return
        raise GateError('GitHub REST pagination did not finish')

    def pulls(self):
        return self.pages(f'{self.root}/pulls?state=open&sort=created&direction=asc')

    def pull(self, pr_number):
        return self.request(f'{self.root}/pulls/{number(pr_number)}')[0]

    def comments(self, pr_number):
        return self.pages(f'{self.root}/issues/{number(pr_number)}/comments')

    def threads(self, pr_number):
        variables = {'owner': self.owner, 'repo': self.name, 'number': number(pr_number), 'cursor': None}
        seen = set()
        for _ in range(1000):
            payload, _ = self.request('/graphql', {'query': THREAD_QUERY, 'variables': variables})
            if payload.get('errors'):
                raise GateError('GitHub GraphQL returned errors')
            page = payload['data']['repository']['pullRequest']['reviewThreads']
            if not isinstance(page['nodes'], list):
                raise GateError('invalid GitHub thread page')
            yield from page['nodes']
            info = page['pageInfo']
            if info['hasNextPage'] is False:
                return
            cursor = info['endCursor']
            if info['hasNextPage'] is not True or not isinstance(cursor, str) or not cursor or cursor in seen:
                raise GateError('invalid GitHub GraphQL cursor')
            seen.add(cursor)
            variables['cursor'] = cursor
        raise GateError('GitHub GraphQL pagination did not finish')

    def publish(self, sha, result):
        state, description = result
        # GitHub lists statuses in reverse chronological order. Avoid identical
        # writes from our issuer (the limit is 1000 statuses per SHA/context).
        for status in self.pages(f'{self.root}/commits/{sha}/statuses'):
            if status['context'].lower() == CONTEXT:
                issuer = (status.get('creator') or {}).get('login')
                if issuer == 'github-actions[bot]' and (status['state'], status['description']) == result:
                    return
                break
        self.request(f'{self.root}/statuses/{sha}',
                     {'context': CONTEXT, 'state': state, 'description': description})


def event_selection(event, payload):
    """Return (whether to evaluate, PR number or None for all open PRs)."""
    if event in ('schedule', 'workflow_dispatch'):
        return True, None
    if event == 'issue_comment':
        issue = payload['issue']
        return (True, number(issue['number'])) if issue.get('pull_request') else (False, None)
    if event == 'pull_request_target':
        return True, number(payload['pull_request']['number'])
    raise GateError('unsupported GitHub event')


INPUT_ERRORS = (GateError, KeyError, TypeError, AttributeError, ValueError)


def run(api, selected):
    groups = {}
    for pr in api.pulls():
        groups.setdefault(head_sha(pr), {})[number(pr['number'])] = pr
    failed = False
    for sha, group in groups.items():
        if selected is not None and selected not in group:
            continue
        results = []
        active = []
        for pr_number, pr in group.items():
            try:
                dependency_bot = pr['user']['login'] == DEPENDABOT and pr['user']['type'] == 'Bot'
                result = (evaluate(pr) if dependency_bot else
                          evaluate(pr, tuple(api.comments(pr_number)), tuple(api.threads(pr_number))))
                current = api.pull(pr_number)
                if current['state'] != 'open' or head_sha(current) != sha:
                    continue  # Never post a result for this PR's old head.
            except INPUT_ERRORS as error:
                failed = True
                diagnostic = str(error) if isinstance(error, GateError) else 'invalid GitHub data'
                print(f'PR #{pr_number}: {diagnostic}', file=sys.stderr)
                # If a success was written previously, try to revoke it.
                result = ('pending', 'Could not verify Codex review evidence')
            active.append(pr_number)
            results.append(result)
        if not results:
            continue
        # GitHub commit statuses are not scoped to a PR. If open PRs share a
        # head, never let the cleanest PR (or Dependabot) unblock its siblings.
        result = min(results, key=lambda item: ('failure', 'pending', 'success').index(item[0]))
        if len(results) > 1 and result[0] != 'success':
            result = (result[0], 'Shared head: not all open PRs cleared the Codex gate')
        try:
            api.publish(sha, result)
            print(f'PR(s) {", ".join(map(str, active))} {sha[:12]}: {result[0]} - {result[1]}')
        except INPUT_ERRORS as error:
            failed = True
            diagnostic = str(error) if isinstance(error, GateError) else 'invalid GitHub status data'
            print(f'{sha[:12]}: could not publish {CONTEXT}: {diagnostic}', file=sys.stderr)
    return int(failed)


def main():
    try:
        event = os.environ['GITHUB_EVENT_NAME']
        payload = {} if event in ('schedule', 'workflow_dispatch') else json.loads(
            Path(os.environ['GITHUB_EVENT_PATH']).read_text(encoding='utf-8'))
        should_run, selected = event_selection(event, payload)
        if not should_run:
            return 0
        token = os.environ.get('GH_TOKEN')
        if not token:
            raise GateError('missing caller GITHUB_TOKEN')
        return run(GitHub(os.environ['GITHUB_REPOSITORY'], token), selected)
    except (*INPUT_ERRORS, OSError) as error:
        diagnostic = str(error) if isinstance(error, GateError) else 'invalid event or GitHub data'
        print(f'{CONTEXT}: {diagnostic}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
