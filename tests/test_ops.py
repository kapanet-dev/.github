# SPDX-License-Identifier: AGPL-3.0-only
import json
import re
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "ops"))
from _github import GitHub, OpsError
from label_prs import match_rule
from merge_ready import blockers
from project_sync import desired_fields
import roadmap_spec
from roadmap_sync import Roadmap

FIXTURES = json.loads(
    Path(__file__).with_name("codex_gate_fixtures.json").read_text(encoding="utf-8")
)
CASES = {case["name"]: case for case in FIXTURES["cases"]}
PR = {"mergeStateStatus": "CLEAN", "headRefOid": FIXTURES["pr"]["head"]["sha"]}


class OperatorTests(unittest.TestCase):
    def test_branch_matching_and_precedence(self):
        self.assertEqual(
            match_rule("ci/codex-gate-update"), (("type:task", "area:ci"), "M1")
        )
        self.assertEqual(match_rule("ci/checks"), (("type:task", "area:ci"), None))
        self.assertEqual(match_rule("fix/regression"), (("type:bug",), None))
        self.assertIsNone(match_rule("prefix/fix/regression"))

    def test_merge_clean_current_only(self):
        clean = CASES["completed-clean"]
        api = Mock()
        current = {**FIXTURES["pr"], "draft": False}
        api.pull.return_value = current
        api.comments.return_value = clean["comments"]
        api.threads.return_value = []
        api.reactions.return_value = []
        api.reviews.return_value = []
        pr = {**PR, "number": current["number"]}
        self.assertEqual(blockers(api, pr), [])
        self.assertTrue(blockers(api, {**pr, "headRefOid": "f" * 40}))
        self.assertTrue(blockers(api, {**pr, "mergeStateStatus": "BLOCKED"}))
        api.threads.return_value = CASES["unresolved-finding-thread"]["threads"]
        self.assertTrue(blockers(api, pr))
        api.threads.return_value = []
        api.pull.side_effect = [current, {**current, "draft": True}]
        self.assertEqual(blockers(api, pr), ["PR head or eligibility changed"])

    def test_merge_uses_same_reaction_fallback_as_gate(self):
        from codex_gate import timestamp

        signals = FIXTURES["additional_signals"]
        api = Mock()
        current = {
            **FIXTURES["pr"],
            "draft": False,
            "created_at": "2026-12-07T08:00:00Z",
        }
        api.pull.return_value = current
        api.comments.return_value = [signals["security_receipt"]]
        api.threads.return_value = []
        api.reactions.return_value = [signals["reaction"]]
        api.reviews.return_value = []
        api.head_activity_at.return_value = timestamp("2026-12-07T09:00:00Z")
        pr = {**PR, "number": current["number"]}
        self.assertEqual(blockers(api, pr), [])
        api.head_activity_at.return_value = None
        self.assertTrue(blockers(api, pr))

    def test_project_field_defaults_and_preservation(self):
        item = {
            "state": "open",
            "labels": [{"name": "needs:review"}, {"name": "priority:high"}],
        }
        self.assertEqual(
            desired_fields(item, None), {"Priority": "High", "Status": "In Progress"}
        )
        self.assertEqual(desired_fields(item, "Todo"), {"Priority": "High"})
        self.assertEqual(
            desired_fields({**item, "state": "closed"}, "Todo"),
            {"Priority": "High", "Status": "Done"},
        )

    def test_pagination_reads_remaining_graphql_threads(self):
        gh = GitHub(auth="offline-placeholder")
        gh.gql = Mock(
            side_effect=[
                {
                    "items": {
                        "nodes": [1],
                        "pageInfo": {"hasNextPage": True, "endCursor": "next"},
                    }
                },
                {"items": {"nodes": [2], "pageInfo": {"hasNextPage": False}}},
            ]
        )
        self.assertEqual(list(gh.graph_pages("query", ("items",))), [1, 2])
        self.assertEqual(gh.gql.call_args.kwargs, {"cursor": "next"})

    def test_roadmap_duplicate_title_fails_before_write(self):
        gh = Mock()
        gh.pages.return_value = [
            {"title": "same", "number": 1},
            {"title": "same", "number": 2},
        ]
        roadmap = Roadmap(gh, "example", {}, False)
        with self.assertRaises(OpsError):
            roadmap.ensure_issue("demo", "same", "body", "M0", ())
        gh.api.assert_not_called()

    def test_roadmap_unchanged_issue_does_not_write(self):
        gh = Mock()
        gh.pages.side_effect = [
            [
                {
                    "title": "same",
                    "number": 1,
                    "body": "body",
                    "labels": [{"name": "type:task"}],
                    "milestone": {"number": 2},
                }
            ],
            [{"title": "Initial", "number": 2}],
        ]
        spec = {"MILESTONES": {"M0": ("Initial", "")}, "TITLE_LABELS": {}}
        Roadmap(gh, "example", spec, False).ensure_issue(
            "demo", "same", "body", "M0", ["type:task"]
        )
        gh.api.assert_not_called()


class RoadmapSpecTests(unittest.TestCase):
    def test_completed_beyond_current_checklists(self):
        from completed_issues import inventory

        gh = Mock()
        gh.graph_pages.side_effect = [
            [
                {"name": name, "isArchived": name == "old"}
                for name in (".github", "old", "exam")
            ],
            [
                dict(
                    number=1,
                    state="OPEN",
                    stateReason=None,
                    body="- [x] org/exam#3 example\n- [x] org/exam#5 missing",
                )
            ],
            [
                dict(number=n, state="CLOSED", stateReason=reason)
                for n, reason in [
                    (2, "COMPLETED"),
                    (3, "COMPLETED"),
                    (4, "NOT_PLANNED"),
                ]
            ],
        ]
        result = inventory(gh, "org")
        self.assertEqual(result["other_completed"], ["exam#2"])
        self.assertEqual(result["checked_completed"], ["exam#3"])
        self.assertEqual(result["unconfirmed_checks"], ["exam#5"])
        self.assertEqual(result["closed_by_reason"], {"COMPLETED": 2, "NOT_PLANNED": 1})

    def test_numbered_roadmap(self):
        groups = {"M0": roadmap_spec.HANDOFF, **roadmap_spec.EPICS}
        seen = {}
        parents = [12, 5, 6, 7, 8, 9, 10, 11, 21, 27, 71, 72, 73, 74]
        self.assertEqual(set(groups), {f"M{i}" for i in range(len(parents))})
        for key, number in enumerate(parents):
            group = groups[f"M{key}"]
            self.assertEqual(group["number"], number)
            for repo, _, body, child in group["children"]:
                self.assertIsInstance(child, int)
                self.assertGreater(child, 0)
                self.assertIsNone(body)
                self.assertNotIn((repo, child), seen)
                seen[repo, child] = number
            if "## 하위 이슈" in group["body"] or key == 0:
                rows = re.findall(
                    r"^- \[[ xX]\] kapanet-dev/([\w.-]+)#(\d+)\b", group["body"], re.M
                )
                self.assertCountEqual(
                    [(r, int(n)) for r, n in rows],
                    [(r, n) for r, _, _, n in group["children"]],
                    f"M{key} checklist differs from registered children",
                )
        for pair, parent in [
            (("kapa_exam", 20), 8),
            (("kapa_runtime", 81), 6),
            ((".github", 59), 12),
            ((".github", 87), 12),
            ((".github", 88), 27),
            ((".github", 85), 12),
            (("kapa_exam", 81), 7),
            (("kapa_exam", 91), 7),
            (("kapa_runtime", 150), 6),
            (("kapa_runtime", 145), 11),
            (("kapa_runtime", 126), 71),
            (("kapa_mcp", 98), 73),
            ((".github", 24), 21),
        ]:
            self.assertEqual(seen[pair], parent)

    def test_renamed_issues_only_link_once(self):
        gh = Mock()
        links = {}

        def pages(path):
            if path.endswith("/sub_issues"):
                return links.get(path, [])
            if path.endswith("/labels"):
                return [{"name": name} for name in roadmap_spec.LABELS]
            self.assertTrue(path.endswith("/milestones?state=all"))
            return [
                {"title": v[0], "number": i}
                for i, v in enumerate(roadmap_spec.MILESTONES.values(), 1)
            ]

        def api(path, *, method="GET", payload=None):
            if method == "POST":
                self.assertTrue(path.endswith("/sub_issues"))
                links.setdefault(path, []).append({"id": payload["sub_issue_id"]})
                return {}
            self.assertEqual(method, "GET")
            return {
                "number": int(path.split("/")[-1]),
                "id": path,
                "title": "renamed",
                "body": "new notes [x]",
                "labels": [
                    {"name": n}
                    for n in (
                        "type:custom",
                        "priority:custom",
                        "area:custom",
                        "roadmap",
                    )
                ],
                "milestone": {"number": 999},
            }

        gh.api.side_effect = api
        gh.pages.side_effect = pages
        for _ in range(2):
            Roadmap(gh, "example", vars(roadmap_spec), False).sync()
        for group in [roadmap_spec.HANDOFF, *roadmap_spec.EPICS.values()]:
            path = f"repos/example/.github/issues/{group['number']}/sub_issues"
            self.assertEqual(
                links[path],
                [
                    {"id": f"repos/example/{repo}/issues/{n}"}
                    for repo, _, _, n in group["children"]
                ],
            )

    def test_m8_m9_present(self):
        for key in ("M8", "M9"):
            self.assertIn(key, roadmap_spec.MILESTONES)
            self.assertIn(key, roadmap_spec.EPICS)
            self.assertTrue(roadmap_spec.EPICS[key]["children"])
        self.assertEqual(len(roadmap_spec.EPICS["M9"]["children"]), 22)

    def test_epic_labels_match_milestones(self):
        self.assertEqual(
            set(roadmap_spec.EPIC_LABELS), set(roadmap_spec.EPICS) | {"M0"}
        )
        self.assertEqual(
            set(roadmap_spec.EPICS) - set(roadmap_spec.MILESTONES) - {"M0"}, set()
        )
        for key in ("M8", "M9"):
            self.assertIn(key, roadmap_spec.EPIC_LABELS)

    def test_label_repos_cover_agent_kit_and_ops_use_it(self):
        self.assertIn("agent-kit", roadmap_spec.LABEL_REPOS)
        self.assertEqual(
            len(roadmap_spec.LABEL_REPOS), len(set(roadmap_spec.LABEL_REPOS))
        )
        ops = Path(__file__).resolve().parents[1] / "scripts" / "ops"
        for name in ("label_prs.py", "project_sync.py"):
            self.assertIn("LABEL_REPOS", (ops / name).read_text(encoding="utf-8"))

    def test_spec_has_no_stale_namespace_or_local_paths(self):
        text = Path(roadmap_spec.__file__).read_text(encoding="utf-8")
        self.assertNotIn("pacappkor", text.lower())
        self.assertIn("kapanet-dev", text)
        for marker in ("C:\\Users", "C:/Users", "/Users/", "Desktop", "_secrets"):
            self.assertNotIn(marker, text)
