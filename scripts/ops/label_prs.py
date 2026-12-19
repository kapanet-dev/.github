# SPDX-License-Identifier: AGPL-3.0-only
"""Add rule-based labels and milestones to open PRs (never remove either)."""

import re

from _github import GitHub, entry, parser, repo_name
from roadmap_spec import LABEL_REPOS, MILESTONES

RULES = (
    (r"^revised/", ("type:review", "area:ledger"), "M3"),
    (r"^drafts/", ("type:review", "area:ledger", "needs:review"), "M3"),
    (r"^ci/codex-gate", ("type:task", "area:ci"), "M1"),
    (r"^(ci[/-]|ci-efficiency)", ("type:task", "area:ci"), None),
    (r"^dependabot/", ("area:security",), "M6"),
    (r"^accumulation-", ("type:task", "area:data"), "M2"),
    (r"^fix/", ("type:bug",), None),
    (r"^(docs?[/-]|wiki)", ("type:docs", "area:docs"), None),
    (r"^tools/", ("type:task", "area:ci"), None),
)


def match_rule(branch):
    return next(
        (
            (labels, milestone)
            for pattern, labels, milestone in RULES
            if re.search(pattern, branch)
        ),
        None,
    )


def main():
    p = parser(__doc__)
    p.add_argument("--repo", action="append", type=repo_name)
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    if args.owner != "kapanet-dev" and not args.repo:
        p.error("--repo is required for another owner")
    gh = GitHub()
    for repo in dict.fromkeys(args.repo or LABEL_REPOS):
        target = f"{args.owner}/{repo}"
        ms = {
            m["title"]: m["number"]
            for m in gh.pages(f"repos/{target}/milestones?state=open")
        }
        for pr in gh.prs(target, "number,headRefName,labels,milestone", limit=200):
            rule = match_rule(pr["headRefName"])
            if rule is None:
                continue
            labels, key = rule
            have = {label["name"] for label in pr["labels"]}
            add = [label for label in labels if label not in have]
            milestone = MILESTONES[key][0] if key and not pr["milestone"] else None
            number = ms.get(milestone)
            if not add and number is None:
                continue
            print(
                f"{target}#{pr['number']} {pr['headRefName']}: +{add} {milestone if number else ''}"
            )
            if args.dry_run:
                continue
            endpoint = f"repos/{target}/issues/{pr['number']}"
            if add:
                gh.api(f"{endpoint}/labels", method="POST", payload={"labels": add})
            if number is not None:
                gh.api(endpoint, method="PATCH", payload={"milestone": number})


if __name__ == "__main__":
    entry(main)
