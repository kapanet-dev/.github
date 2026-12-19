# SPDX-License-Identifier: AGPL-3.0-only
"""List or squash-merge clean PRs with a completed Codex review on their head."""

from pathlib import Path
import sys

from _github import GitHub, entry, parser

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from codex_gate import GitHub as GateGitHub, head_sha, inspect_pr  # noqa: E402


def blockers(api, pr):
    if pr["mergeStateStatus"] != "CLEAN":
        return [f"merge={pr['mergeStateStatus']}"]
    n = pr["number"]
    expected_head = pr["headRefOid"]
    current = api.pull(n)
    if (
        current["state"] != "open"
        or current["draft"]
        or head_sha(current) != expected_head
    ):
        return ["PR head or eligibility changed"]
    status, reason = inspect_pr(api, current)
    if status != "success":
        return [reason]
    current = api.pull(n)
    if (
        current["state"] != "open"
        or current["draft"]
        or head_sha(current) != expected_head
    ):
        return ["PR head or eligibility changed"]
    return []


def main():
    p = parser(__doc__, repo=True)
    p.add_argument("--merge", action="store_true")
    p.add_argument("--prefix", default="")
    args = p.parse_args()
    gh = GitHub()
    target = f"{args.owner}/{args.repo}"
    gate = GateGitHub(target, gh.env["GH_TOKEN"])
    prs = gh.prs(target, "number,isDraft,headRefOid,headRefName,mergeStateStatus")
    for pr in sorted(prs, key=lambda pr: pr["number"]):
        if pr["isDraft"] or not pr["headRefName"].startswith(args.prefix):
            continue
        n = pr["number"]
        why = blockers(gate, pr)
        if why:
            print(f"#{n} wait: {'; '.join(why)}")
        elif args.merge:
            gh.run(
                "pr",
                "merge",
                str(n),
                "-R",
                f"github.com/{target}",
                "--squash",
                "--delete-branch",
                "--match-head-commit",
                pr["headRefOid"],
                write=True,
                decode=False,
            )
            print(f"#{n} merged/queued")
        else:
            print(f"#{n} READY")


if __name__ == "__main__":
    entry(main)
