# SPDX-License-Identifier: AGPL-3.0-only
"""Add roadmap issues and selected PRs to a user-owned GitHub Project."""

import os
from pathlib import Path

from _github import GitHub, OpsError, entry, parser, positive, repo_name
from roadmap_spec import LABEL_REPOS

PR_LABELS = {"area:ci", "area:data", "area:security", "area:mcp", "type:bug"}
FIELDS = """query($owner:String!,$num:Int!,$cursor:String){
  user(login:$owner){projectV2(number:$num){id fields(first:100,after:$cursor){
    pageInfo{hasNextPage endCursor}
    nodes{... on ProjectV2SingleSelectField{id name options{id name}}}
  }}}
}"""
ITEMS = """query($owner:String!,$num:Int!,$cursor:String){
  user(login:$owner){projectV2(number:$num){items(first:100,after:$cursor){
    pageInfo{hasNextPage endCursor}
    nodes{id content{... on Issue{id} ... on PullRequest{id}}
      status:fieldValueByName(name:"Status"){... on ProjectV2ItemFieldSingleSelectValue{name}}
      priority:fieldValueByName(name:"Priority"){... on ProjectV2ItemFieldSingleSelectValue{name}}
    }
  }}}
}"""
ADD = """mutation($p:ID!,$c:ID!){addProjectV2ItemById(input:{projectId:$p,contentId:$c}){item{id}}}"""
UPDATE = """mutation($p:ID!,$i:ID!,$f:ID!,$o:String!){
  updateProjectV2ItemFieldValue(input:{projectId:$p,itemId:$i,fieldId:$f,
    value:{singleSelectOptionId:$o}}){projectV2Item{id}}
}"""


def desired_fields(target, current_status):
    labels = {label["name"] for label in target["labels"]}
    desired = {}
    for name in ("High", "Normal", "Low"):
        if f"priority:{name.lower()}" in labels:
            desired["Priority"] = name
            break
    if target["state"] == "closed":
        desired["Status"] = "Done"
    elif not current_status:
        desired["Status"] = "In Progress" if "needs:review" in labels else "Todo"
    return desired


def targets_for(gh, owner, repos):
    found = {}
    base = f"repos/{owner}/.github/issues"
    for issue in gh.pages(f"{base}?state=all"):
        labels = {label["name"] for label in issue["labels"]}
        if "pull_request" in issue or not {"type:epic", "roadmap"} & labels:
            continue
        found[issue["node_id"]] = issue
        if "type:epic" in labels:
            for child in gh.pages(f"{base}/{issue['number']}/sub_issues"):
                found[child["node_id"]] = child
    for repo in repos:
        for pr in gh.pages(f"repos/{owner}/{repo}/issues?state=open"):
            if "pull_request" in pr and PR_LABELS & {
                label["name"] for label in pr["labels"]
            }:
                found[pr["node_id"]] = pr
    return found


def sync(gh, project, owner, num, repos, dry):
    query = "query($owner:String!,$num:Int!){user(login:$owner){projectV2(number:$num){id}}}"
    pid = project.gql(query, owner=owner, num=num)["user"]["projectV2"]["id"]
    path = ("user", "projectV2")
    fields = {
        f["name"]: f
        for f in project.graph_pages(FIELDS, (*path, "fields"), owner=owner, num=num)
        if f and "name" in f
    }
    items = {
        i["content"]["id"]: i
        for i in project.graph_pages(ITEMS, (*path, "items"), owner=owner, num=num)
        if i and (i.get("content") or {}).get("id")
    }
    if "Status" not in fields:
        raise OpsError("The project must have a Status single-select field.")
    targets = targets_for(gh, owner, repos)
    plan = []
    for node, target in targets.items():
        item = items.get(node, {})
        have = {
            name: (item.get(name.lower()) or {}).get("name")
            for name in ("Priority", "Status")
        }
        changes = []
        for name, value in desired_fields(target, have["Status"]).items():
            if name not in fields or have[name] == value:
                continue
            field = fields[name]
            option = next(
                (o["id"] for o in field["options"] if o["name"] == value), None
            )
            if option is None:
                raise OpsError(f"Project is missing the {name} option {value}.")
            changes.append((name, value, field["id"], option))
        if "id" not in item or changes:
            plan.append((node, target, item.get("id"), changes))
    adds = 0
    for node, target, item, changes in plan:
        print(
            "DRY" if dry else "Sync",
            target["html_url"],
            "add" if item is None else "update",
            ", ".join(f"{name}={value}" for name, value, _, _ in changes),
        )
        if item is None:
            adds += 1
            if not dry:
                item = project.gql(ADD, p=pid, c=node, write=True)[
                    "addProjectV2ItemById"
                ]["item"]["id"]
        if not dry:
            for _, _, field, option in changes:
                project.gql(UPDATE, p=pid, i=item, f=field, o=option, write=True)
    print(f"items: {len(targets)} ({'would add' if dry else 'added'} {adds})")


def main():
    p = parser(__doc__)
    p.add_argument("--project", type=positive, default=1)
    p.add_argument(
        "--repo",
        action="append",
        type=repo_name,
        help="repo to scan for PRs; repeatable",
    )
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    if args.owner != "kapanet-dev" and not args.repo:
        p.error("--repo is required for another owner")
    gh = GitHub()
    path = os.environ.get("PROJECT_TOKEN_FILE")
    if path:
        auth = Path(path).read_text(encoding="utf-8-sig").strip()
        if not auth:
            raise OpsError("PROJECT_TOKEN_FILE is empty.")
    elif args.dry_run:
        auth = None
    else:
        raise OpsError("PROJECT_TOKEN_FILE must be set for Project mutations.")
    sync(
        gh,
        GitHub(auth=auth),
        args.owner,
        args.project,
        dict.fromkeys(args.repo or LABEL_REPOS),
        args.dry_run,
    )


if __name__ == "__main__":
    entry(main)
