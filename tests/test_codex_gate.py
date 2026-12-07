# SPDX-License-Identifier: GPL-3.0-only
import copy
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import codex_gate as gate

# Offline response fixtures modeled on the supplied Codex marker and GitHub
# API shapes; PR IDs, users, timestamps and commit IDs are synthetic.
FIXTURES = json.loads(Path(__file__).with_name('codex_gate_fixtures.json').read_text(encoding='utf-8'))
PR = FIXTURES['pr']
CASES = {item['name']: item for item in FIXTURES['cases']}
CLEAN = CASES['completed-clean']['comments'][0]
FINDING = CASES['unresolved-finding-thread']['threads'][0]
HEAD = PR['head']['sha']


class WorkflowTests(unittest.TestCase):
    def test_status_writing_caller_has_only_trusted_triggers(self):
        lines = (ROOT / 'templates' / 'codex-gate.yml').read_text(encoding='utf-8').splitlines()
        # CI has no YAML dependency. Match the canonical trigger block exactly
        # so new events or a change in syntax require review.
        self.assertEqual(lines.count('on:'), 1)
        start, permissions, jobs = (lines.index(key) for key in ('on:', 'permissions:', 'jobs:'))
        self.assertEqual(lines[start + 1:permissions], [
            '  pull_request_target:',
            '    types: [opened, synchronize, reopened]',
            '  issue_comment:',
            '    types: [created, edited]',
            '  schedule:',
            "    - cron: '7,37 * * * *'",
            '  workflow_dispatch:',
        ])
        self.assertEqual(lines[permissions + 1:jobs], [
            '  statuses: write',
            '  pull-requests: read',
        ])


class RuleTests(unittest.TestCase):
    def test_cases(self):
        for item in CASES.values():
            with self.subTest(item['name']):
                pr = {**PR, 'user': item.get('user', PR['user'])}
                self.assertEqual(gate.evaluate(pr, item['comments'], item['threads'])[0], item['expected'])

    def test_comment_edited_later_wins_over_greater_id(self):
        edited = {**CLEAN, 'updated_at': '2026-12-07T12:11:00Z'}
        running = CASES['running']['comments'][0]
        self.assertEqual(gate.evaluate(PR, [edited, running])[0], 'success')
        self.assertEqual(gate.evaluate(PR, [CLEAN, running])[0], 'pending')
        self.assertEqual(gate.evaluate(PR, [{**CLEAN, 'updated_at': running['updated_at']}, running])[0], 'pending')

    def test_newest_malformed_marker_does_not_fall_back(self):
        for body in ('<!-- codex-review-state:v1 {not-json} -->',
                     CLEAN['body'].replace(':v1', ':v2'),
                     CLEAN['body'].replace('codex-review-state:v1', 'codex-review-state v2'),
                     CLEAN['body'].replace('"status":"completed"', '"status":"running","status":"completed"'),
                     CLEAN['body'] + CLEAN['body']):
            with self.subTest(body=body):
                self.assertEqual(gate.evaluate(PR, [CLEAN, {**CLEAN, 'id': 99, 'body': body}])[0], 'pending')

    def test_only_actual_bot_can_supply_state(self):
        for login, actor_type in (('contributor', 'User'), (gate.REST_BOT, 'User'), ('other[bot]', 'Bot')):
            forged = {**CLEAN, 'user': {'login': login, 'type': actor_type}}
            self.assertEqual(gate.evaluate(PR, [forged])[0], 'pending')
        self.assertEqual(gate.evaluate(PR, [{**CLEAN, 'body': 'Looks good', 'reactions': {'+1': 1}}])[0], 'pending')

    def test_prior_resolved_findings_do_not_block(self):
        resolved = {**FINDING, 'isResolved': True}
        comments = CASES['unresolved-finding-thread']['comments']
        self.assertEqual(gate.evaluate(PR, comments, [resolved])[0], 'success')
        # Only a thread's author matters; a similarly named human isn't Codex.
        human = {'isResolved': False, 'comments': {'nodes': [
            {'author': {'login': gate.GRAPHQL_BOT, '__typename': 'User'}}]}}
        self.assertEqual(gate.evaluate(PR, comments, [human])[0], 'success')
        human['comments']['nodes'][0]['author'] = None
        self.assertEqual(gate.evaluate(PR, comments, [human])[0], 'pending')

    def test_state_requires_real_boolean_and_blocks_reported_findings(self):
        body = CLEAN['body'].replace('"has_any_findings":false', '"has_any_findings":true')
        for value, expected in (('true', 'failure'), ('"false"', 'pending'), ('0', 'pending')):
            comment = {**CLEAN, 'body': body.replace('"has_unresolved_findings":false',
                                                     f'"has_unresolved_findings":{value}')}
            self.assertEqual(gate.evaluate(PR, [comment])[0], expected)

    def test_security_review_must_be_completed_for_same_head(self):
        body = CASES['security-review-failed']['comments'][0]['body']
        completed = body.replace('"failed"', '"completed"')
        self.assertEqual(gate.evaluate(PR, [{**CLEAN, 'body': completed}])[0], 'success')
        stale_security = completed[:completed.rindex(HEAD)] + 'a' * 40 + completed[completed.rindex(HEAD) + 40:]
        self.assertEqual(gate.evaluate(PR, [{**CLEAN, 'body': stale_security}])[0], 'pending')
        self.assertEqual(gate.evaluate(PR, [{**CLEAN, 'body': body.replace('"failed"', '"running"')}])[0], 'pending')

    def test_security_null_findings_are_allowed_only_when_completed(self):
        review = {'commit_sha': HEAD, 'status': 'completed',
                  'has_any_findings': None, 'has_unresolved_findings': None}
        self.assertEqual(gate.review_status(review, HEAD, 'security'), ('success', ''))
        self.assertEqual(gate.review_status({**review, 'status': 'running'}, HEAD, 'security')[0], 'pending')
        self.assertEqual(gate.review_status({**review, 'has_unresolved_findings': False}, HEAD, 'security'),
                         ('pending', 'Invalid security review state'))
        self.assertEqual(gate.review_status(review, HEAD, 'code'), ('pending', 'Invalid code review state'))
        missing = {key: value for key, value in review.items() if key != 'has_any_findings'}
        self.assertEqual(gate.review_status(missing, HEAD, 'security')[0], 'pending')
        self.assertEqual(gate.review_status({**review, 'status': 'failed'}, HEAD, 'security')[0], 'pending')
        self.assertEqual(gate.review_status({**review, 'has_any_findings': False,
                                             'has_unresolved_findings': True}, HEAD, 'security')[0], 'pending')
        self.assertEqual(gate.review_status({**review, 'status': 'failed', 'has_any_findings': False,
                                             'has_unresolved_findings': False}, HEAD, 'security')[0], 'failure')

    def test_events_use_pr_number_not_event_sha(self):
        payload = {'pull_request': {'number': 17, 'head': {'sha': 'ignored'}}}
        self.assertEqual(gate.event_selection('pull_request_target', payload), (True, 17))
        self.assertEqual(gate.event_selection('schedule', {}), (True, None))
        self.assertEqual(gate.event_selection('workflow_dispatch', {}), (True, None))
        self.assertEqual(gate.event_selection('issue_comment', {'issue': {'number': 7}}), (False, None))
        issue = {'number': 7, 'pull_request': {'url': 'ignored'}}
        self.assertEqual(gate.event_selection('issue_comment', {'issue': issue}), (True, 7))

    def test_untrusted_pr_events_are_rejected(self):
        for event in ('pull_request', 'pull_request_review', 'pull_request_review_comment'):
            with self.subTest(event=event), self.assertRaises(gate.GateError):
                gate.event_selection(event, {'pull_request': {'number': 17}})


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.api = gate.GitHub('example/repo', 'fixture-only')
        self.api.request = Mock()

    def test_rest_pages_do_not_follow_server_supplied_urls(self):
        self.api.request.side_effect = [([CLEAN], '<https://invalid.example>; rel="next"'), ([], '')]
        self.assertEqual(list(self.api.comments(17)), [CLEAN])
        self.assertEqual([call.args[0] for call in self.api.request.call_args_list], [
            '/repos/example/repo/issues/17/comments?per_page=100&page=1',
            '/repos/example/repo/issues/17/comments?per_page=100&page=2'])

    def test_review_thread_pagination_and_cursor(self):
        def request(path, payload):
            self.assertEqual(path, '/graphql')
            cursor = payload['variables']['cursor']
            more = cursor is None
            if not more:
                self.assertEqual(cursor, 'second')
            threads = {'nodes': [] if more else [FINDING],
                       'pageInfo': {'hasNextPage': more, 'endCursor': 'second'}}
            return {'data': {'repository': {'pullRequest': {'reviewThreads': threads}}}}, ''
        self.api.request.side_effect = request
        self.assertEqual(list(self.api.threads(17)), [FINDING])
        self.assertEqual(self.api.request.call_count, 2)

    def test_partial_graphql_error_cannot_pass(self):
        self.api.request.return_value = ({'errors': [{'message': 'Permission denied'}], 'data': {}}, '')
        with self.assertRaises(gate.GateError):
            list(self.api.threads(17))

    def test_status_write_and_deduplication(self):
        result = ('pending', 'Wait')
        self.api.request.side_effect = [([], ''), ({}, ''), ([{
            'creator': {'login': 'github-actions[bot]'}, 'context': gate.CONTEXT,
            'state': result[0], 'description': result[1]}], '')]
        self.api.publish(HEAD, result)
        self.api.publish(HEAD, result)
        self.assertEqual(self.api.request.call_count, 3)
        self.api.request.assert_any_call(f'/repos/example/repo/statuses/{HEAD}', {
            'context': 'codex-review', 'state': 'pending', 'description': 'Wait'})

    def test_http_request_uses_fixed_github_origin_without_redirects(self):
        api = gate.GitHub('example/repo', 'fixture-only')
        response = io.BytesIO(b'{}')
        response.headers = {}
        with patch.object(api.opener, 'open', return_value=response) as request:
            api.request('/graphql', {'query': 'fixture'})
        sent = request.call_args.args[0]
        self.assertEqual(sent.full_url, 'https://api.github.com/graphql')
        self.assertEqual(sent.get_header('Authorization'), 'Bearer fixture-only')
        self.assertIsNone(gate.NoRedirect().redirect_request(None, None, 302, '', {}, 'https://invalid.example'))


class RunTests(unittest.TestCase):
    def setUp(self):
        self.api = Mock()
        self.api.pulls.return_value = [PR]
        self.api.comments.return_value = [CLEAN]
        self.api.threads.return_value = []
        self.api.pull.return_value = PR
        self.output = io.StringIO()
        for stream in (redirect_stdout(self.output), redirect_stderr(self.output)):
            stream.__enter__()
            self.addCleanup(stream.__exit__, None, None, None)

    def test_new_head_during_run_never_receives_old_decision(self):
        self.api.pull.return_value = {**PR, 'head': {'sha': 'a' * 40}}
        self.assertEqual(gate.run(self.api, 17), 0)
        self.api.publish.assert_not_called()

    def test_scan_continues_on_api_error_and_replaces_prior_success(self):
        dependency_pr = {**PR, 'number': 19, 'head': {'sha': 'a' * 40}, 'user': CASES['dependabot']['user']}
        self.api.pulls.return_value = [PR, dependency_pr]
        self.api.pull.side_effect = [dependency_pr]
        self.api.threads.side_effect = gate.GateError('GitHub GraphQL returned errors')
        self.assertEqual(gate.run(self.api, None), 1)
        self.api.comments.assert_called_once_with(17)
        self.assertEqual([(call.args[0], call.args[1][0]) for call in self.api.publish.call_args_list],
                         [(HEAD, 'pending'), ('a' * 40, 'success')])

    def test_scheduled_sweep_reevaluates_all_heads_after_thread_resolution(self):
        second_head = 'a' * 40
        second_pr = {**PR, 'number': 19, 'head': {'sha': second_head}}
        self.api.pulls.return_value = [PR, second_pr]
        self.api.pull.side_effect = [PR, second_pr, PR, second_pr]
        self.api.threads.side_effect = [[FINDING], [], [{**FINDING, 'isResolved': True}], []]
        second_comment = {**CLEAN, 'body': CLEAN['body'].replace(HEAD, second_head)}
        self.api.comments.side_effect = [[CLEAN], [second_comment]] * 2
        should_run, selected = gate.event_selection('schedule', {})
        self.assertTrue(should_run)
        for _ in range(2):
            self.assertEqual(gate.run(self.api, selected), 0)
        self.assertEqual([(call.args[0], call.args[1][0]) for call in self.api.publish.call_args_list],
                         [(HEAD, 'failure'), (second_head, 'success'),
                          (HEAD, 'success'), (second_head, 'success')])

    def test_shared_head_cannot_be_unblocked_by_dependabot(self):
        dependency_pr = {**PR, 'number': 19, 'user': CASES['dependabot']['user']}
        self.api.pulls.return_value = [PR, dependency_pr]
        self.api.pull.side_effect = [PR, dependency_pr]
        self.api.threads.return_value = [copy.deepcopy(FINDING)]
        self.assertEqual(gate.run(self.api, 19), 0)
        self.api.comments.assert_called_once_with(17)
        self.api.publish.assert_called_once_with(HEAD, ('failure', 'Shared head: not all open PRs cleared the Codex gate'))

    def test_closed_or_unselected_pr_posts_nothing(self):
        self.api.pull.return_value = {**PR, 'state': 'closed'}
        self.assertEqual(gate.run(self.api, 19), 0)
        self.api.comments.assert_not_called()
        self.assertEqual(gate.run(self.api, 17), 0)
        self.api.publish.assert_not_called()


if __name__ == '__main__':
    unittest.main()
