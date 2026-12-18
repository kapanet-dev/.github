# SPDX-License-Identifier: AGPL-3.0-only
"""Reconcile roadmap labels, milestones, epics, child issues and sub-issue links."""

import runpy

from _github import GitHub, OpsError, entry, parser, repo_name
import roadmap_spec


class Roadmap:
    def __init__(self, gh, owner, spec, dry):
        self.gh, self.owner, self.spec, self.dry = gh, owner, spec, dry
        self.milestones, self.issues = {}, {}

    def endpoint(self, repo, suffix):
        return f"repos/{self.owner}/{repo_name(repo)}/{suffix}"

    def write(self, path, method, payload):
        if self.dry:
            print(
                "DRY",
                method,
                path,
                payload.get("title") or payload.get("name") or ", ".join(payload),
            )
            return {"number": None, "id": None, "title": payload.get("title")}
        return self.gh.api(path, method=method, payload=payload)

    def ensure_labels(self, repo):
        path = self.endpoint(repo, "labels")
        have = {label["name"] for label in self.gh.pages(path)}
        for name, (color, desc) in self.spec["LABELS"].items():
            if name not in have:
                self.write(
                    path, "POST", {"name": name, "color": color, "description": desc}
                )

    def milestone(self, repo, key):
        if repo not in self.milestones:
            path = self.endpoint(repo, "milestones?state=all")
            self.milestones[repo] = {
                m["title"]: m["number"] for m in self.gh.pages(path)
            }
        found = self.milestones[repo]
        title, desc = self.spec["MILESTONES"][key]
        if title not in found:
            found[title] = self.write(
                self.endpoint(repo, "milestones"),
                "POST",
                {"title": title, "description": desc},
            )["number"]
        return found[title]

    def ensure_issue(self, repo, title, body, key, labels, existing=None):
        base = self.endpoint(repo, "issues")
        if existing is not None:
            if type(existing) is not int or existing < 1:
                raise OpsError("Invalid existing issue number in the roadmap spec.")
            have = self.gh.api(f"{base}/{existing}")
            if "pull_request" in have:
                raise OpsError(
                    "The roadmap spec refers to a pull request instead of an issue."
                )
            title = have["title"]
        else:
            if repo not in self.issues:
                self.issues[repo] = {}
                for issue in self.gh.pages(f"{base}?state=all"):
                    if "pull_request" not in issue:
                        self.issues[repo].setdefault(issue["title"], []).append(issue)
            matches = self.issues[repo].get(title, [])
            if len(matches) > 1:
                raise OpsError(
                    f"Ambiguous issue title in {repo}; reconcile duplicates first."
                )
            have = matches[0] if matches else None
        labels = list(
            dict.fromkeys([*labels, *self.spec["TITLE_LABELS"].get(title, [])])
        )
        ms = self.milestone(repo, key)
        if have is None:
            new = self.write(
                base,
                "POST",
                {"title": title, "body": body, "milestone": ms, "labels": labels},
            )
            self.issues[repo][title] = [new]
            return new
        preserve = self.spec.get("PRESERVE_EXISTING", False)
        current = {x["name"] for x in have.get("labels", [])}
        occupied = {name.partition(":")[0] for name in current}
        path = f"{base}/{have['number']}"
        missing = [
            label
            for label in labels
            if label not in current
            and not (
                preserve
                and label.partition(":")[0] in occupied & {"priority", "area", "type"}
            )
        ]
        if missing:
            self.write(f"{path}/labels", "POST", {"labels": missing})
        milestone = (have.get("milestone") or {}).get("number")
        patch = {}
        if milestone is None or (not preserve and milestone != ms):
            patch["milestone"] = ms
        if (
            body is not None
            and have.get("body") != body
            and (not preserve or not have.get("body"))
        ):
            patch["body"] = body
        if patch:
            self.write(path, "PATCH", patch)
        return have

    def sync_group(self, key, group, parent_labels):
        children = [
            (
                repo,
                self.ensure_issue(
                    repo, title, body, key, self.spec["EPIC_LABELS"][key], existing
                ),
            )
            for repo, title, body, existing in group.get("children", [])
        ]
        body = group["body"]
        if key != "M0" and "## 하위 이슈" not in body:
            lines = [
                f"- [ ] {self.owner}/{repo}#{child['number'] or '<new>'} {child['title']}"
                for repo, child in children
            ]
            body = body.strip() + "\n\n## 하위 이슈\n" + "\n".join(lines) + "\n"
        parent = self.ensure_issue(
            ".github", group["title"], body, key, parent_labels, group.get("number")
        )
        path = self.endpoint(
            ".github", f"issues/{parent['number'] or '<new>'}/sub_issues"
        )
        linked = (
            {s["id"] for s in self.gh.pages(path)}
            if children and parent["number"]
            else set()
        )
        for _, child in children:
            if child["id"] not in linked:
                self.write(path, "POST", {"sub_issue_id": child["id"]})
                if child["id"] is not None:
                    linked.add(child["id"])
        print(f"{key}: .github#{parent['number'] or '<new>'}, {len(children)} children")

    def sync(self):
        for repo in dict.fromkeys(self.spec["LABEL_REPOS"]):
            self.ensure_labels(repo)
        for key, epic in self.spec["EPICS"].items():
            self.sync_group(key, epic, ("type:epic", self.spec["EPIC_LABELS"][key][1]))
        self.sync_group("M0", self.spec["HANDOFF"], ("roadmap", "type:docs"))


def main():
    p = parser(__doc__)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--spec", help="trusted Python spec matching roadmap_spec.py")
    args = p.parse_args()
    if args.owner != "kapanet-dev" and not args.spec:
        p.error(
            "--spec is required for another owner (the bundled issue numbers are KAPA-specific)"
        )
    spec = runpy.run_path(args.spec) if args.spec else vars(roadmap_spec)
    Roadmap(GitHub(), args.owner, spec, args.dry_run).sync()


if __name__ == "__main__":
    entry(main)
