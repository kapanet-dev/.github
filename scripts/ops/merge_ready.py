# SPDX-License-Identifier: GPL-3.0-only
"""List or squash-merge clean PRs with a completed Codex review on their head."""
from pathlib import Path
import sys

from _github import GitHub, entry, parser

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from codex_gate import latest_state, review_status, thread_status  # noqa: E402


def blockers(pr, comments, threads):
    why = []
    if pr['mergeStateStatus'] != 'CLEAN':
        why.append(f"merge={pr['mergeStateStatus']}")
    state = latest_state(comments)
    checks = [thread_status(threads)]
    if state is None:
        why.append('no valid Codex state')
    else:
        checks.append(review_status(state.get('code_review'), pr['headRefOid'], 'code'))
        if 'security_review' in state:
            checks.append(review_status(state['security_review'], pr['headRefOid'], 'security'))
    return why + [message for status, message in checks if status != 'success']


def main():
    p = parser(__doc__, repo=True)
    p.add_argument('--merge', action='store_true')
    p.add_argument('--prefix', default='')
    args = p.parse_args()
    gh = GitHub()
    target = f'{args.owner}/{args.repo}'
    prs = gh.prs(target, 'number,isDraft,headRefOid,headRefName,mergeStateStatus')
    for pr in sorted(prs, key=lambda pr: pr['number']):
        if pr['isDraft'] or not pr['headRefName'].startswith(args.prefix):
            continue
        n = pr['number']
        why = blockers(pr, gh.comments(target, n), gh.threads(target, n))
        if why:
            print(f'#{n} wait: {"; ".join(why)}')
        elif args.merge:
            gh.run('pr', 'merge', str(n), '-R', f'github.com/{target}', '--squash',
                   '--delete-branch', '--match-head-commit', pr['headRefOid'], write=True, decode=False)
            print(f'#{n} merged/queued')
        else:
            print(f'#{n} READY')


if __name__ == '__main__':
    entry(main)
