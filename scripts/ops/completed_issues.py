# SPDX-License-Identifier: AGPL-3.0-only
"""List completed issues separately from live epic checklists. Read only."""

from collections import Counter
import json
import re

from _github import GitHub, OpsError, entry, parser

REPOS = """
query($owner:String!, $cursor:String) {
  repositoryOwner(login:$owner) {
    repositories(first:100,after:$cursor,ownerAffiliations:[OWNER]) {
      nodes{name isArchived} pageInfo{hasNextPage endCursor}
    }
  }
}
"""
ISSUES = """
query($owner:String!, $repo:String!, $cursor:String, $readBody:Boolean!) {
  repository(owner:$owner,name:$repo) {
    issues(first:100,after:$cursor) {
      nodes{number state stateReason body @include(if:$readBody)}
      pageInfo{hasNextPage endCursor}
    }
  }
}
"""


def inventory(gh, owner):
    repos = set()
    rows = {}
    checked = set()
    pattern = re.compile(
        r"^- \[[xX]\] " + re.escape(owner) + r"/([\w.-]+)#(\d+)\b", re.M
    )
    for repo in gh.graph_pages(REPOS, ("repositoryOwner", "repositories"), owner=owner):
        name = repo["name"]
        if repo["isArchived"]:
            continue
        if name in repos:
            raise OpsError("Duplicate repository. Retry the inventory.")
        repos.add(name)
        for row in gh.graph_pages(
            ISSUES,
            ("repository", "issues"),
            owner=owner,
            repo=name,
            readBody=name == ".github",
        ):
            key = f"{name}#{row['number']}"
            if key in rows:
                raise OpsError("Duplicate issue. Retry the inventory.")
            rows[key] = row["state"], row["stateReason"]
            if name == ".github" and row["state"] == "OPEN":
                checked.update(f"{r}#{i}" for r, i in pattern.findall(row["body"]))
    if ".github" not in repos:
        raise OpsError("Roadmap repository unavailable.")
    completed = {key for key, state in rows.items() if state == ("CLOSED", "COMPLETED")}
    reasons = Counter(
        reason or "UNKNOWN" for state, reason in rows.values() if state == "CLOSED"
    )
    return dict(
        repositories=len(repos),
        issues=len(rows),
        closed_by_reason=dict(reasons),
        checked_completed=sorted(checked & completed),
        other_completed=sorted(completed - checked),
        unconfirmed_checks=sorted(checked - completed),
    )


def main():
    args = parser(__doc__).parse_args()
    print(json.dumps(inventory(GitHub(), args.owner), indent=2))


if __name__ == "__main__":
    entry(main)
