# SPDX-License-Identifier: AGPL-3.0-only
"""Resolve Codex threads after fixes are pushed, then request a new review."""

from _github import GitHub, entry, is_codex, parser, positive


def main():
    p = parser(__doc__, repo=True)
    p.add_argument("pr", type=positive)
    p.add_argument("--no-review", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    gh = GitHub()
    target = f"{args.owner}/{args.repo}"
    threads = list(gh.threads(target, args.pr))
    done = 0
    for t in threads:
        first = (t["comments"]["nodes"] or [{}])[0]
        if t["isResolved"] or not is_codex(first.get("author")):
            continue
        if not args.dry_run:
            gh.gql(
                "mutation($id:ID!){resolveReviewThread(input:{threadId:$id}){thread{isResolved}}}",
                id=t["id"],
                write=True,
            )
        print("would resolve" if args.dry_run else "resolved", first.get("path"))
        done += 1
    if not args.no_review:
        if args.dry_run:
            print("would post @codex review")
        else:
            gh.run(
                "pr",
                "comment",
                str(args.pr),
                "-R",
                f"github.com/{target}",
                "-b",
                "@codex review",
                write=True,
                decode=False,
            )
    print(f"{target}#{args.pr}: {done} threads")


if __name__ == "__main__":
    entry(main)
