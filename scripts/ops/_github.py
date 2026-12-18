# SPDX-License-Identifier: AGPL-3.0-only
"""Shared, GitHub.com-only CLI transport for the operator tools."""

import argparse
import json
import os
import re
import subprocess
import sys
import time


class OpsError(Exception):
    pass


def owner_name(value):
    if not re.fullmatch(r"[A-Za-z0-9-]+", value):
        raise argparse.ArgumentTypeError("invalid GitHub owner")
    return value


def repo_name(value):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", value) or value in {".", ".."}:
        raise argparse.ArgumentTypeError("invalid repository name")
    return value


def parser(description, *, repo=False):
    p = argparse.ArgumentParser(description=description)
    p.add_argument("--owner", type=owner_name, default="kapanet-dev")
    if repo:
        p.add_argument("repo", type=repo_name)
    return p


def positive(value):
    n = int(value)
    if n < 1:
        raise argparse.ArgumentTypeError("expected a positive number")
    return n


def entry(main):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (
        OpsError,
        OSError,
        ValueError,
        KeyError,
        TypeError,
        subprocess.TimeoutExpired,
    ) as exc:
        # Only controlled messages are logged, never raw response bodies or secrets.
        raise SystemExit(
            str(exc)
            if isinstance(exc, OpsError)
            else "Local/API input error; operation stopped."
        ) from None


class GitHub:
    def __init__(self, *, auth=None):
        self.env = dict(
            os.environ,
            GH_HOST="github.com",
            GH_PROMPT_DISABLED="1",
            GH_DEBUG="",
            GH_NO_UPDATE_NOTIFIER="1",
            GH_PAGER="",
        )
        if auth is not None:
            self.env["GH_TOKEN"] = auth
        if not self.env.get("GH_TOKEN"):
            raise OpsError("GH_TOKEN must be set.")
        self.last_write = None

    def run(self, *args, payload=None, write=False, decode=True):
        if write:
            if self.last_write is not None:
                time.sleep(max(0, 1.1 - (time.monotonic() - self.last_write)))
            self.last_write = time.monotonic()
        result = subprocess.run(
            ["gh", *args],
            env=self.env,
            capture_output=True,
            input=json.dumps(payload).encode("utf-8") if payload is not None else b"",
            timeout=90,
            check=False,
        )
        if result.returncode:
            err = result.stderr.decode("utf-8", errors="replace")
            http = re.search(r"\bHTTP (\d{3})\b", err)
            code = f" (HTTP {http[1]})" if http else ""
            raise OpsError(f"GitHub CLI request failed{code}; operation stopped.")
        return json.loads(result.stdout) if decode and result.stdout.strip() else None

    def api(self, endpoint, *, method="GET", payload=None):
        args = ["api", "--hostname", "github.com", "-X", method, endpoint]
        if payload is not None:
            args += ["--input", "-"]
        return self.run(*args, payload=payload, write=method != "GET")

    def pages(self, endpoint):
        sep = "&" if "?" in endpoint else "?"
        for page in range(1, 1001):
            rows = self.api(f"{endpoint}{sep}per_page=100&page={page}")
            if not isinstance(rows, list):
                raise OpsError("Invalid REST response.")
            yield from rows
            if len(rows) < 100:
                return
        raise OpsError("REST pagination did not finish.")

    def gql(self, query, *, write=False, **variables):
        result = self.run(
            "api",
            "--hostname",
            "github.com",
            "graphql",
            "--input",
            "-",
            payload={"query": query, "variables": variables},
            write=write,
        )
        if not result or result.get("errors") or not result.get("data"):
            raise OpsError("GitHub GraphQL request returned errors.")
        return result["data"]

    def graph_pages(self, query, path, **variables):
        cursor, seen = None, set()
        for _ in range(1000):
            page = self.gql(query, cursor=cursor, **variables)
            for key in path:
                page = page[key]
            yield from page["nodes"]
            info = page["pageInfo"]
            if info["hasNextPage"] is False:
                return
            cursor = info["endCursor"]
            if info["hasNextPage"] is not True or not cursor or cursor in seen:
                raise OpsError("Invalid GraphQL cursor.")
            seen.add(cursor)
        raise OpsError("GraphQL pagination did not finish.")

    def prs(self, target, fields, limit=300):
        return self.run(
            "pr",
            "list",
            "-R",
            f"github.com/{target}",
            "--state",
            "open",
            "--limit",
            str(limit),
            "--json",
            fields,
        )

    def comments(self, target, pr):
        return self.pages(f"repos/{target}/issues/{pr}/comments")

    def threads(self, target, pr):
        owner, repo = target.split("/")
        return self.graph_pages(
            THREADS,
            ("repository", "pullRequest", "reviewThreads"),
            owner=owner,
            repo=repo,
            n=pr,
        )


THREADS = """query($owner:String!,$repo:String!,$n:Int!,$cursor:String){
  repository(owner:$owner,name:$repo){pullRequest(number:$n){
    reviewThreads(first:100,after:$cursor){pageInfo{hasNextPage endCursor}
      nodes{id isResolved comments(first:1){nodes{author{login __typename} path line body}}}
    }
  }}
}"""


def is_codex(author):
    return bool(
        author
        and author.get("__typename") == "Bot"
        and author.get("login")
        in ("chatgpt-codex-connector", "chatgpt-codex-connector[bot]")
    )
