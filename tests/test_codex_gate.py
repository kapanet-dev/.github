# SPDX-License-Identifier: AGPL-3.0-only
import copy
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import codex_gate as gate

ROOT = Path(__file__).resolve().parents[1]

# Offline response fixtures modeled on the supplied Codex marker and GitHub
# API shapes; PR IDs, users, timestamps and commit IDs are synthetic.
FIXTURES = json.loads(
    Path(__file__).with_name("codex_gate_fixtures.json").read_text(encoding="utf-8")
)
PR = FIXTURES["pr"]
CASES = {item["name"]: item for item in FIXTURES["cases"]}
CLEAN = CASES["completed-clean"]["comments"][0]
FINDING = CASES["unresolved-finding-thread"]["threads"][0]
HEAD = PR["head"]["sha"]


class WorkflowTests(unittest.TestCase):
    def test_status_writing_caller_has_only_trusted_triggers(self):
        lines = (
            (ROOT / "templates" / "codex-gate.yml")
            .read_text(encoding="utf-8")
            .splitlines()
        )
        # CI has no YAML dependency. Match the canonical trigger block exactly
        # so new events or a change in syntax require review.
        self.assertEqual(lines.count("on:"), 1)
        start, permissions, jobs = (
            lines.index(key) for key in ("on:", "permissions:", "jobs:")
        )
        self.assertEqual(
            lines[start + 1 : permissions],
            [
                "  pull_request_target:",
                "    types: [opened, synchronize, reopened, ready_for_review]",
                "  issue_comment:",
                "    types: [created, edited]",
                "  schedule:",
                "    - cron: '7,37 * * * *'",
                "  workflow_dispatch:",
            ],
        )
        # Only read scopes besides statuses; issues/contents are needed on private repos.
        self.assertEqual(
            lines[permissions + 1 : jobs],
            [
                "  contents: read",
                "  issues: read",
                "  statuses: write",
                "  pull-requests: read",
            ],
        )

    def test_central_caller_matches_template(self):
        central = (
            (ROOT / ".github/workflows/codex-review.yml")
            .read_text(encoding="utf-8")
            .splitlines()
        )
        template = (
            (ROOT / "templates/codex-gate.yml").read_text(encoding="utf-8").splitlines()
        )
        self.assertEqual(
            central[central.index("on:") : -1], template[template.index("on:") : -1]
        )
        uses = "    uses: kapanet-dev/.github/.github/workflows/codex-gate.yml@"
        self.assertEqual(central[-1], uses + "9ebe2b50448764d2c67d547f8b86834c19054362")
        self.assertEqual(
            template[-1], uses + "54b1b2d643f68f1f52005fcddf56779e42b50dab"
        )


class RuleTests(unittest.TestCase):
    def test_cases(self):
        for item in CASES.values():
            with self.subTest(item["name"]):
                pr = {**PR, "user": item.get("user", PR["user"])}
                self.assertEqual(
                    gate.evaluate(pr, item["comments"], item["threads"])[0],
                    item["expected"],
                )

    def test_comment_edited_later_wins_over_greater_id(self):
        edited = {**CLEAN, "updated_at": "2026-12-07T12:11:00Z"}
        running = CASES["running"]["comments"][0]
        self.assertEqual(gate.evaluate(PR, [edited, running])[0], "success")
        self.assertEqual(gate.evaluate(PR, [CLEAN, running])[0], "pending")
        self.assertEqual(
            gate.evaluate(
                PR, [{**CLEAN, "updated_at": running["updated_at"]}, running]
            )[0],
            "pending",
        )

    def test_newest_malformed_marker_does_not_fall_back(self):
        for body in (
            "<!-- codex-review-state:v1 {not-json} -->",
            CLEAN["body"].replace(":v1", ":v2"),
            CLEAN["body"].replace("codex-review-state:v1", "codex-review-state v2"),
            CLEAN["body"].replace(
                '"status":"completed"', '"status":"running","status":"completed"'
            ),
            CLEAN["body"] + CLEAN["body"],
        ):
            with self.subTest(body=body):
                self.assertEqual(
                    gate.evaluate(PR, [CLEAN, {**CLEAN, "id": 99, "body": body}])[0],
                    "pending",
                )

    def test_only_actual_bot_can_supply_state(self):
        for login, actor_type in (
            ("contributor", "User"),
            (gate.REST_BOT, "User"),
            ("other[bot]", "Bot"),
        ):
            forged = {**CLEAN, "user": {"login": login, "type": actor_type}}
            self.assertEqual(gate.evaluate(PR, [forged])[0], "pending")
        self.assertEqual(
            gate.evaluate(
                PR, [{**CLEAN, "body": "Looks good", "reactions": {"+1": 1}}]
            )[0],
            "pending",
        )

    def test_all_unresolved_threads_block_until_resolved(self):
        resolved = {**FINDING, "isResolved": True}
        comments = CASES["unresolved-finding-thread"]["comments"]
        self.assertEqual(gate.evaluate(PR, comments, [resolved])[0], "success")
        # A human thread blocks independently of bot identity.
        human = {
            "isResolved": False,
            "comments": {
                "nodes": [{"author": {"login": gate.GRAPHQL_BOT, "__typename": "User"}}]
            },
        }
        self.assertEqual(gate.evaluate(PR, comments, [human])[0], "pending")
        human["comments"]["nodes"][0]["author"] = None
        self.assertEqual(gate.evaluate(PR, comments, [human])[0], "pending")

    def test_state_requires_real_boolean_and_blocks_reported_findings(self):
        body = CLEAN["body"].replace(
            '"has_any_findings":false', '"has_any_findings":true'
        )
        for value, expected in (
            ("true", "failure"),
            ('"false"', "pending"),
            ("0", "pending"),
        ):
            comment = {
                **CLEAN,
                "body": body.replace(
                    '"has_unresolved_findings":false',
                    f'"has_unresolved_findings":{value}',
                ),
            }
            self.assertEqual(gate.evaluate(PR, [comment])[0], expected)

    def test_code_review_alone_and_null_optional_fields(self):
        state = gate.parse_state(CLEAN["body"])
        for extra in (
            None,
            {
                "status": None,
                "commit_sha": None,
                "has_any_findings": None,
                "has_unresolved_findings": None,
            },
            {"status": "failed"},
        ):
            with self.subTest(extra=extra):
                body = (
                    "<!-- codex-review-state:v1 "
                    + json.dumps({**state, "security_review": extra})
                    + " -->"
                )
                self.assertEqual(
                    gate.evaluate(PR, [{**CLEAN, "body": body}])[0], "success"
                )

    def test_completed_requires_both_flags_explicitly_false(self):
        code = gate.parse_state(CLEAN["body"])["code_review"]
        for key in ("has_any_findings", "has_unresolved_findings"):
            for value in (None, 0, "false", True):
                with self.subTest(key=key, value=value):
                    self.assertNotEqual(
                        gate.review_status({**code, key: value}, HEAD)[0], "success"
                    )
            incomplete = dict(code)
            del incomplete[key]
            self.assertEqual(gate.review_status(incomplete, HEAD)[0], "pending")

    def test_events_use_pr_number_not_event_sha(self):
        payload = {"pull_request": {"number": 17, "head": {"sha": "ignored"}}}
        self.assertEqual(
            gate.event_selection("pull_request_target", payload), (True, 17)
        )
        self.assertEqual(gate.event_selection("schedule", {}), (True, None))
        self.assertEqual(gate.event_selection("workflow_dispatch", {}), (True, None))
        self.assertEqual(
            gate.event_selection("issue_comment", {"issue": {"number": 7}}),
            (False, None),
        )
        issue = {"number": 7, "pull_request": {"url": "ignored"}}
        self.assertEqual(
            gate.event_selection("issue_comment", {"issue": issue}), (True, 7)
        )

    def test_untrusted_pr_events_are_rejected(self):
        for event in (
            "pull_request",
            "pull_request_review",
            "pull_request_review_comment",
        ):
            with self.subTest(event=event), self.assertRaises(gate.GateError):
                gate.event_selection(event, {"pull_request": {"number": 17}})


class SignalTests(unittest.TestCase):
    signals = FIXTURES["additional_signals"]
    pr = {**PR, "created_at": "2026-12-07T08:00:00Z"}
    floor = "2026-12-07T09:00:00Z"
    bot = CLEAN["user"]

    def verdict(self, *, floor=True, **signals):
        head_at = (
            gate.timestamp(self.floor if floor is True else floor) if floor else None
        )
        return gate.evaluate(self.pr, head_at=head_at, **signals)[0]

    def test_security_only_is_not_a_code_review(self):
        receipt = self.signals["security_receipt"]
        self.assertEqual(self.verdict(comments=[receipt]), "pending")
        self.assertEqual(self.verdict(comments=[CLEAN, receipt]), "success")
        state = {"security_review": gate.parse_state(CLEAN["body"])["code_review"]}
        body = "<!-- codex-review-state:v1 " + json.dumps(state) + " -->"
        self.assertEqual(
            self.verdict(
                comments=[{**CLEAN, "body": body}, receipt],
                reactions=[self.signals["reaction"]],
            ),
            "pending",
        )

    def test_newer_signals_override_completed_state_even_with_later_thumb(self):
        at = CLEAN["updated_at"]
        thumb = {**self.signals["reaction"], "created_at": "2026-12-07T13:00:00Z"}
        eyes = {**thumb, "content": "eyes", "created_at": at}
        review = {
            **self.signals["findings_review"],
            "commit_id": HEAD,
            "submitted_at": at,
        }
        self.assertEqual(
            self.verdict(comments=[CLEAN], reactions=[eyes, thumb]), "pending"
        )
        self.assertEqual(
            self.verdict(comments=[CLEAN], reactions=[thumb], reviews=[review]),
            "failure",
        )
        pending = {**review, "state": "PENDING", "submitted_at": None}
        self.assertEqual(self.verdict(comments=[CLEAN], reviews=[pending]), "pending")

    def test_ambiguous_receipts_never_supply_approval(self):
        clean = self.signals["clean_comment"]
        for suffix in (
            gate.RECEIPT,
            "**Reviewed commit:** " + chr(96) + HEAD + chr(96),
        ):
            with self.subTest(suffix=suffix):
                body = clean["body"] + "\n" + suffix
                self.assertEqual(
                    self.verdict(comments=[{**clean, "body": body}]), "pending"
                )

    def test_resolved_findings_on_head_still_require_a_clean_review(self):
        body = CLEAN["body"].replace(
            '"has_any_findings":false', '"has_any_findings":true'
        )
        comment = {**CLEAN, "body": body}
        self.assertEqual(
            self.verdict(
                comments=[comment],
                threads=[{**FINDING, "isResolved": True}],
                reactions=[self.signals["reaction"]],
            ),
            "failure",
        )

    def test_real_reaction_shape_and_strict_time_and_bot_identity(self):
        reaction = self.signals["reaction"]
        self.assertEqual(self.verdict(reactions=[reaction]), "success")
        self.assertEqual(
            self.verdict(reactions=[{**reaction, "user": self.bot}]), "success"
        )
        for floor in (None, reaction["created_at"], "2026-12-07T12:00:00Z"):
            self.assertEqual(self.verdict(floor=floor, reactions=[reaction]), "pending")
        for user in (
            {"login": "human", "type": "User", "id": 123},
            {"login": gate.REST_BOT, "type": "User"},
            {"login": gate.REST_BOT, "type": "User", "id": 123},
            {"login": "other[bot]", "type": "Bot"},
        ):
            self.assertEqual(
                self.verdict(reactions=[{**reaction, "user": user}]), "pending"
            )
        self.assertEqual(
            self.verdict(
                floor=self.signals["stale_reaction_head_activity"],
                reactions=[self.signals["stale_reaction"]],
            ),
            "pending",
        )

    def test_receipts_lgtm_and_comment_creation_not_edit(self):
        clean = self.signals["clean_comment"]
        for body in (
            clean["body"],
            "LGTM",
            "Codex Review: Didn't find any major issues. :+1:",
        ):
            self.assertEqual(
                self.verdict(comments=[{**clean, "body": body}]), "success"
            )
        self.assertEqual(self.verdict(comments=[]), "pending")
        self.assertEqual(
            self.verdict(comments=[{**clean, "created_at": self.floor}]), "pending"
        )
        stale = {**clean, "body": clean["body"].replace(HEAD[:10], "a" * 10)}
        self.assertEqual(self.verdict(comments=[stale]), "pending")
        self.assertEqual(
            self.verdict(comments=[{**clean, "body": "LGTM\n\nP1: Findings"}]),
            "pending",
        )
        self.assertEqual(
            self.verdict(
                comments=[{**clean, "user": {"login": gate.REST_BOT, "type": "User"}}]
            ),
            "pending",
        )

    def test_all_observed_clean_suffixes_as_comments_and_reviews(self):
        clean = self.signals["clean_comment"]
        receipt_line = clean["body"].splitlines()[2]
        for line in self.signals["observed_clean_lines"]:
            with self.subTest(line=line):
                for body in (line, clean["body"].replace(receipt_line, line, 1)):
                    self.assertEqual(
                        self.verdict(comments=[{**clean, "body": body}]), "success"
                    )
                    review = {
                        "state": "COMMENTED",
                        "commit_id": HEAD,
                        "user": self.bot,
                        "submitted_at": clean["created_at"],
                        "body": body,
                    }
                    self.assertEqual(self.verdict(reviews=[review]), "success")
                reaction = self.signals["reaction"]
                later = {
                    **clean,
                    "body": line,
                    "created_at": "2026-12-07T12:15:00Z",
                    "updated_at": "2026-12-07T12:15:00Z",
                }
                self.assertEqual(
                    self.verdict(comments=[later], reactions=[reaction]), "success"
                )

    def test_unknown_clean_text_is_pending_not_a_finding_or_an_approval(self):
        clean = self.signals["clean_comment"]
        reaction = self.signals["reaction"]
        for body in (
            "Codex Review: Didn't find any major issues. Unrecognized suffix!",
            "LGTM\n\nUnrecognized extra text",
            clean["body"] + "\n\nUnrecognized extra text",
        ):
            with self.subTest(body=body):
                self.assertEqual(gate.body_signal(body, HEAD), "unknown")
                old = {**clean, "body": body}
                later = {**old, "updated_at": "2026-12-07T12:15:00Z"}
                self.assertEqual(self.verdict(comments=[old]), "pending")
                self.assertEqual(
                    self.verdict(comments=[old], reactions=[reaction]), "success"
                )
                self.assertEqual(
                    self.verdict(comments=[later], reactions=[reaction]), "pending"
                )
                review = {
                    "state": "COMMENTED",
                    "commit_id": HEAD,
                    "user": self.bot,
                    "submitted_at": later["updated_at"],
                    "body": body,
                }
                self.assertEqual(
                    self.verdict(reviews=[review], reactions=[reaction]), "pending"
                )
                self.assertEqual(
                    self.verdict(
                        reviews=[{**review, "state": "CHANGES_REQUESTED"}],
                        reactions=[reaction],
                    ),
                    "failure",
                )

    def test_review_submission_and_newer_findings_win(self):
        review = self.signals["findings_review"]
        reaction = self.signals["reaction"]
        clear = {
            **review,
            "commit_id": HEAD,
            "body": "LGTM",
            "submitted_at": reaction["created_at"],
        }
        self.assertEqual(self.verdict(reviews=[clear]), "success")
        self.assertEqual(
            self.verdict(reviews=[{**clear, "state": "APPROVED", "body": ""}]),
            "success",
        )
        self.assertEqual(
            self.verdict(reviews=[{**clear, "commit_id": "a" * 40}]), "pending"
        )
        self.assertEqual(
            self.verdict(reactions=[reaction], reviews=[review]), "success"
        )
        for at in (reaction["created_at"], "2026-12-07T12:00:00Z"):
            self.assertEqual(
                self.verdict(
                    reactions=[reaction], reviews=[{**review, "submitted_at": at}]
                ),
                "failure",
            )
        self.assertEqual(
            self.verdict(
                reactions=[reaction], reviews=[{**clear, "state": "CHANGES_REQUESTED"}]
            ),
            "failure",
        )
        newer = {
            **self.signals["clean_comment"],
            "body": "Findings: P1",
            "updated_at": "2026-12-07T12:15:00Z",
        }
        self.assertEqual(
            self.verdict(reactions=[reaction], comments=[newer]), "failure"
        )

    def test_running_and_blocking_state_or_threads_are_not_overridden(self):
        reaction = self.signals["reaction"]
        eyes = {**reaction, "content": "eyes", "created_at": "2026-12-07T12:30:00Z"}
        self.assertEqual(self.verdict(reactions=[eyes]), "pending")
        self.assertEqual(self.verdict(reactions=[reaction, eyes]), "pending")
        self.assertEqual(
            self.verdict(reactions=[reaction, {**eyes, "created_at": self.floor}]),
            "success",
        )
        self.assertEqual(
            self.verdict(reactions=[reaction], threads=[FINDING]), "failure"
        )
        for key, outcome in [
            ("running", "pending"),
            ("code-review-failed", "failure"),
        ]:
            self.assertEqual(
                self.verdict(reactions=[reaction], comments=CASES[key]["comments"]),
                outcome,
            )
        broken = {**CLEAN, "body": "<!-- codex-review-state:v1 {broken} -->"}
        self.assertEqual(
            self.verdict(reactions=[reaction], comments=[broken]), "pending"
        )
        old = {**CLEAN, "body": CLEAN["body"].replace(HEAD, "a" * 40)}
        self.assertEqual(self.verdict(reactions=[reaction], comments=[old]), "pending")
        stale_failure = {
            **old,
            "updated_at": "2026-12-07T14:00:00Z",
            "body": old["body"].replace('"completed"', '"failed"'),
        }
        self.assertEqual(
            self.verdict(reactions=[reaction], comments=[stale_failure]), "pending"
        )
        later_eyes = {**eyes, "created_at": "2026-12-07T13:30:00Z"}
        self.assertEqual(
            self.verdict(reactions=[later_eyes], comments=[CLEAN]), "pending"
        )


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.api = gate.GitHub("example/repo", "fixture-only")
        self.api.request = Mock()

    def test_rest_pages_do_not_follow_server_supplied_urls(self):
        self.api.request.side_effect = [
            ([CLEAN], '<https://invalid.example>; rel="next"'),
            ([], ""),
        ]
        self.assertEqual(list(self.api.comments(17)), [CLEAN])
        self.assertEqual(
            [call.args[0] for call in self.api.request.call_args_list],
            [
                "/repos/example/repo/issues/17/comments?per_page=100&page=1",
                "/repos/example/repo/issues/17/comments?per_page=100&page=2",
            ],
        )

    def test_latest_head_activity_only_from_public_head_repository_and_encoded_ref(
        self,
    ):
        pr = {
            **PR,
            "head": {
                **PR["head"],
                "ref": "topic/x&y",
                "repo": {"full_name": "fork/repo"},
            },
        }
        row = {
            "ref": "refs/heads/topic/x&y",
            "after": HEAD,
            "timestamp": SignalTests.floor,
        }
        self.api.request.side_effect = [
            ([row], ""),
            ([{**row, "after": "a" * 40}], ""),
            ([], ""),
        ]
        self.assertEqual(
            self.api.head_activity_at(pr), gate.timestamp(SignalTests.floor)
        )
        self.assertIsNone(self.api.head_activity_at(pr))
        self.assertIsNone(self.api.head_activity_at(pr))
        self.api.request.assert_called_with(
            "/repos/fork/repo/activity?ref=refs%2Fheads%2Ftopic%2Fx%26y"
            "&direction=desc&per_page=1",
            authenticated=False,
        )

    def test_reactions_and_reviews_use_paginated_pr_endpoints(self):
        self.api.request.side_effect = [([], 'rel="next"'), ([], ""), ([], "")]
        self.assertEqual(list(self.api.reactions(17)), [])
        self.assertEqual(list(self.api.reviews(17)), [])
        self.assertEqual(
            [call.args[0] for call in self.api.request.call_args_list],
            [
                "/repos/example/repo/issues/17/reactions?per_page=100&page=1",
                "/repos/example/repo/issues/17/reactions?per_page=100&page=2",
                "/repos/example/repo/pulls/17/reviews?per_page=100&page=1",
            ],
        )

    def test_review_thread_pagination_and_cursor(self):
        def request(path, payload):
            self.assertEqual(path, "/graphql")
            cursor = payload["variables"]["cursor"]
            more = cursor is None
            if not more:
                self.assertEqual(cursor, "second")
            threads = {
                "nodes": [] if more else [FINDING],
                "pageInfo": {"hasNextPage": more, "endCursor": "second"},
            }
            return {
                "data": {"repository": {"pullRequest": {"reviewThreads": threads}}}
            }, ""

        self.api.request.side_effect = request
        self.assertEqual(list(self.api.threads(17)), [FINDING])
        self.assertEqual(self.api.request.call_count, 2)

    def test_partial_graphql_error_cannot_pass(self):
        self.api.request.return_value = (
            {"errors": [{"message": "Permission denied"}], "data": {}},
            "",
        )
        with self.assertRaises(gate.GateError):
            list(self.api.threads(17))

    def test_status_write_and_deduplication(self):
        result = ("pending", "Wait")
        self.api.request.side_effect = [
            ([], ""),
            ({}, ""),
            (
                [
                    {
                        "creator": {"login": "github-actions[bot]"},
                        "context": gate.CONTEXT,
                        "state": result[0],
                        "description": result[1],
                    }
                ],
                "",
            ),
        ]
        self.api.publish(HEAD, result)
        self.api.publish(HEAD, result)
        self.assertEqual(self.api.request.call_count, 3)
        self.api.request.assert_any_call(
            f"/repos/example/repo/statuses/{HEAD}",
            {"context": "codex-review", "state": "pending", "description": "Wait"},
        )

    def test_http_request_uses_fixed_github_origin_without_redirects(self):
        api = gate.GitHub("example/repo", "fixture-only")
        response = io.BytesIO(b"{}")
        response.headers = {}
        with patch.object(api.opener, "open", return_value=response) as request:
            api.request("/graphql", {"query": "fixture"})
        sent = request.call_args.args[0]
        self.assertEqual(sent.full_url, "https://api.github.com/graphql")
        self.assertEqual(sent.get_header("Authorization"), "Bearer fixture-only")
        with patch.object(
            api.opener, "open", return_value=io.BytesIO(b"{}")
        ) as request:
            request.return_value.headers = {}
            api.request("/repos/example/repo/activity", authenticated=False)
        self.assertIsNone(request.call_args.args[0].get_header("Authorization"))
        self.assertIsNone(
            gate.NoRedirect().redirect_request(
                None, None, 302, "", {}, "https://invalid.example"
            )
        )


class RunTests(unittest.TestCase):
    def setUp(self):
        self.api = Mock()
        self.api.pulls.return_value = [PR]
        self.api.comments.return_value = [CLEAN]
        self.api.threads.return_value = []
        self.api.reactions.return_value = []
        self.api.reviews.return_value = []
        self.api.pull.return_value = PR
        self.output = io.StringIO()
        for stream in (redirect_stdout(self.output), redirect_stderr(self.output)):
            stream.__enter__()
            self.addCleanup(stream.__exit__, None, None, None)

    def test_run_uses_head_time_only_for_fallback_and_fails_closed_on_api_error(self):
        self.api.pulls.return_value = [SignalTests.pr]
        self.api.pull.return_value = SignalTests.pr
        self.api.comments.return_value = []
        self.api.reactions.return_value = [SignalTests.signals["reaction"]]
        self.api.head_activity_at.side_effect = [
            gate.timestamp(SignalTests.floor),
            gate.GateError("404"),
        ]
        self.assertEqual(gate.run(self.api, 17), 0)
        self.assertEqual(gate.run(self.api, 17), 1)
        self.assertEqual(
            [call.args[1][0] for call in self.api.publish.call_args_list],
            ["success", "pending"],
        )

    def test_new_head_during_run_never_receives_old_decision(self):
        self.api.pull.return_value = {**PR, "head": {"sha": "a" * 40}}
        self.assertEqual(gate.run(self.api, 17), 0)
        self.api.publish.assert_not_called()

    def test_dependabot_requires_review_and_resolved_threads(self):
        pr = {**PR, "user": CASES["dependabot"]["user"]}
        self.api.comments.return_value = [CLEAN]
        self.api.threads.side_effect = [[FINDING], []]
        self.assertEqual(gate.inspect_pr(self.api, pr)[0], "failure")
        self.assertEqual(gate.inspect_pr(self.api, pr)[0], "success")

    def test_nullable_running_review(self):
        state = gate.parse_state(CLEAN["body"])
        state["code_review"].update(
            status="running", has_any_findings=None, has_unresolved_findings=None
        )
        body = "<!-- codex-review-state:v1 " + json.dumps(state) + " -->"
        self.assertEqual(
            gate.evaluate(PR, [{**CLEAN, "body": body}]),
            ("pending", "Codex code review running"),
        )

    def test_scan_continues_on_api_error_and_replaces_prior_success(self):
        dependency_pr = {
            **PR,
            "number": 19,
            "head": {"sha": "a" * 40},
            "user": CASES["dependabot"]["user"],
        }
        self.api.pulls.return_value = [PR, dependency_pr]
        self.api.pull.side_effect = [dependency_pr]
        self.api.threads.side_effect = [
            gate.GateError("GitHub GraphQL returned errors"),
            [],
        ]
        self.api.comments.side_effect = [[CLEAN], []]
        self.assertEqual(gate.run(self.api, None), 1)
        self.assertEqual(
            [c.args[0] for c in self.api.comments.call_args_list], [17, 19]
        )
        self.assertEqual(
            [
                (call.args[0], call.args[1][0])
                for call in self.api.publish.call_args_list
            ],
            [(HEAD, "pending"), ("a" * 40, "pending")],
        )

    def test_scheduled_sweep_reevaluates_all_heads_after_thread_resolution(self):
        second_head = "a" * 40
        second_pr = {**PR, "number": 19, "head": {"sha": second_head}}
        self.api.pulls.return_value = [PR, second_pr]
        self.api.pull.side_effect = [PR, second_pr, PR, second_pr]
        self.api.threads.side_effect = [
            [FINDING],
            [],
            [{**FINDING, "isResolved": True}],
            [],
        ]
        second_comment = {
            **CLEAN,
            "body": CLEAN["body"].replace(HEAD, second_head),
        }
        self.api.comments.side_effect = [[CLEAN], [second_comment]] * 2
        should_run, selected = gate.event_selection("schedule", {})
        self.assertTrue(should_run)
        for _ in range(2):
            self.assertEqual(gate.run(self.api, selected), 0)
        self.assertEqual(
            [
                (call.args[0], call.args[1][0])
                for call in self.api.publish.call_args_list
            ],
            [
                (HEAD, "failure"),
                (second_head, "success"),
                (HEAD, "success"),
                (second_head, "success"),
            ],
        )

    def test_shared_head_cannot_be_unblocked_by_dependabot(self):
        dependency_pr = {**PR, "number": 19, "user": CASES["dependabot"]["user"]}
        self.api.pulls.return_value = [PR, dependency_pr]
        self.api.pull.side_effect = [PR, dependency_pr]
        self.api.threads.return_value = [copy.deepcopy(FINDING)]
        self.assertEqual(gate.run(self.api, 19), 0)
        self.assertEqual(
            [c.args[0] for c in self.api.comments.call_args_list], [17, 19]
        )
        self.api.publish.assert_called_once_with(
            HEAD, ("failure", "Shared head: not all open PRs cleared the Codex gate")
        )

    def test_closed_or_unselected_pr_posts_nothing(self):
        self.api.pull.return_value = {**PR, "state": "closed"}
        self.assertEqual(gate.run(self.api, 19), 0)
        self.api.comments.assert_not_called()
        self.assertEqual(gate.run(self.api, 17), 0)
        self.api.publish.assert_not_called()


if __name__ == "__main__":
    unittest.main()
