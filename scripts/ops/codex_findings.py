# SPDX-License-Identifier: AGPL-3.0-only
"""Export unresolved Codex inline findings on open, non-draft PRs."""

from collections import Counter
from pathlib import Path
import re

from _github import GitHub, entry, is_codex, parser


def main():
    p = parser(__doc__, repo=True)
    p.add_argument("out", type=Path)
    p.add_argument(
        "--include-reacted",
        action="store_true",
        help="also scan PRs with a thumbs-up reaction",
    )
    args = p.parse_args()
    gh = GitHub()
    target = f"{args.owner}/{args.repo}"
    lines, counts = [], Counter()
    for pr in gh.prs(target, "number,isDraft,headRefName,reactionGroups"):
        thumbs = any(
            g["users"]["totalCount"]
            for g in pr["reactionGroups"]
            if g["content"] == "THUMBS_UP"
        )
        if pr["isDraft"] or (thumbs and not args.include_reacted):
            continue
        for thread in gh.threads(target, pr["number"]):
            c = (thread["comments"]["nodes"] or [{}])[0]
            if thread["isResolved"] or not is_codex(c.get("author")):
                continue
            body = re.sub(r"<!--.*?-->", "", c["body"], flags=re.S).strip()
            match = re.search(r"\[(P\d)", body) or re.search(r"(P\d) Badge", body)
            priority = match[1] if match else "?"
            title = re.sub(
                r"\*\*<sub>.*?</sub>\*\*|\*\*", "", body.split("\n", 1)[0]
            ).strip()
            detail = " ".join(body.split("\n\n")[1:2])[:600]
            counts[priority] += 1
            lines.append(
                f"### #{pr['number']} {pr['headRefName']} [{priority}] {c['path']}:{c.get('line')}\n"
                f"{title}\n{detail}\n"
            )
    args.out.write_text("\n".join(lines), encoding="utf-8")
    print(len(lines), dict(counts))


if __name__ == "__main__":
    entry(main)
