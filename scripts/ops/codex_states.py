# SPDX-License-Identifier: AGPL-3.0-only
"""Summarize Codex review state for open, non-draft PRs."""

from collections import Counter
from pathlib import Path
import sys

from _github import GitHub, entry, parser

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from codex_gate import latest_state  # noqa: E402


def main():
    args = parser(__doc__, repo=True).parse_args()
    gh = GitHub()
    target = f"{args.owner}/{args.repo}"
    summary, rows = Counter(), []
    for pr in gh.prs(target, "number,isDraft,headRefOid,reactionGroups"):
        if pr["isDraft"]:
            continue
        thumbs = sum(
            g["users"]["totalCount"]
            for g in pr["reactionGroups"]
            if g["content"] == "THUMBS_UP"
        )
        state = latest_state(gh.comments(target, pr["number"]))
        if state is None:
            key = "no-state"
        else:
            cr = state.get("code_review")
            sr = state.get("security_review")
            cr = cr if isinstance(cr, dict) else {}
            sr = sr if isinstance(sr, dict) else {}
            stale = cr.get("commit_sha") != pr["headRefOid"]
            key = (
                f"code={cr.get('status')}/{'F' if cr.get('has_unresolved_findings') else 'ok'}"
                f" sec={sr.get('status')}/{'F' if sr.get('has_unresolved_findings') else 'ok'}"
                f"{' STALE' if stale else ''} thumbs={thumbs}"
            )
        summary[key] += 1
        rows.append((pr["number"], key))
    for key, count in summary.most_common():
        print(count, key)
    print("sec-failed:", " ".join(str(n) for n, k in rows if "sec=failed" in k))
    print(
        "no-state/stale:",
        " ".join(str(n) for n, k in rows if k == "no-state" or "STALE" in k),
    )


if __name__ == "__main__":
    entry(main)
