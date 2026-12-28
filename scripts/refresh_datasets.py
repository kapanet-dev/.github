# SPDX-License-Identifier: AGPL-3.0-only
"""Refresh the public dataset catalog using anonymous HTTPS only."""

import argparse
import json
import os
import re
import tempfile
import urllib.request
from hashlib import sha256
from pathlib import Path

TARGET = Path(__file__).resolve().parents[1] / "docs/datasets.json"
LIST = "api/datasets?author=kapanet-dev&limit=100&full=true"
PAIR = "stats/current/manifest.json"
EXAM = ("provenance.json", "v3/provenance.json", PAIR)
EXPECTED = {
    "kapanet-dev/kapa-exam-1st": ("kapa_exam", EXAM),
    "kapanet-dev/kapa-exam-1st-difficulty": ("kapa_exam", ()),
    "kapanet-dev/kapa-exam-2nd": ("kapa_exam", EXAM),
    "kapanet-dev/kapa-market-data": ("kapa_runtime", ("manifests/release.json",)),
    "kapanet-dev/kapa-market-stats": ("kapa_runtime", ("provenance.json",)),
    "kapanet-dev/rone-stats": ("kapa_runtime", ("manifests/release.json",)),
    "kapanet-dev/kosis-stats": (None, ("manifest.json",)),
    "kapanet-dev/kapa-official-prices-standard-land": (None, ("manifest.json",)),
    "kapanet-dev/kapa-official-prices-standard-house": (None, ("manifest.json",)),
    "kapanet-dev/kapa-official-prices-apartment": (None, ("manifest.json",)),
}


def require(ok, label):
    if not ok:
        raise ValueError(label)


def fetch(path):
    limit = (16 if path.startswith("api/") else 2) * 1024**2
    with urllib.request.urlopen(
        "https://huggingface.co/" + path, timeout=30
    ) as response:
        require(
            response.status == 200
            and 'rel="next"' not in response.headers.get("Link", ""),
            "partial response " + path,
        )
        data = response.read(limit + 1)
        require(
            0 < len(data) <= limit
            and int(response.headers.get("Content-Length", len(data))) == len(data),
            "invalid length " + path,
        )
        return data


def head(row):
    name = row["id"]
    require(
        name in EXPECTED
        and row["private"] is False
        and row["gated"] is False
        and row.get("disabled", False) is False
        and re.fullmatch("[0-9a-f]{40}", row["sha"]),
        "unexpected or unavailable dataset " + name,
    )
    return row["sha"]


def inventory(read):
    rows = json.loads(read(LIST))
    heads = {row["id"]: head(row) for row in rows}
    require(
        len(rows) == len(EXPECTED) and heads.keys() == EXPECTED.keys(),
        "inventory drift",
    )
    return heads


def inspect_repo(read, name, revision, files):
    row = json.loads(read("api/datasets/" + name))
    require(row["id"] == name and head(row) == revision, "head changed " + name)
    paths = [item["rfilename"] for item in row["siblings"]]
    selected = [
        p
        for p in paths
        if p == "README.md" or re.search("manifest|provenance", p, re.I)
    ]
    require(sorted(selected) == sorted(files), "metadata drift " + name)


def check_lifecycle(profiles):
    require(
        isinstance(profiles, dict) and profiles.keys() == EXPECTED.keys(),
        "management coverage",
    )
    for name, record in profiles.items():
        require(
            isinstance(record, dict)
            and set(record) == {"collection", "unit", "mode", "dependencies"},
            "management fields",
        )
        require(
            record["collection"] in ("Market", "Official Prices", "Exams"), "collection"
        )
        require(
            isinstance(record["unit"], str) and record["unit"].strip(), "resume unit"
        )
        if name.startswith("kapanet-dev/kapa-exam-"):
            require(record["collection"] == "Exams", "exam collection")
        elif name.startswith("kapanet-dev/kapa-official-prices-"):
            require(record["collection"] == "Official Prices", "price collection")
        elif name.startswith("kapanet-dev/kapa-market-") or name in (
            "kapanet-dev/rone-stats",
            "kapanet-dev/kosis-stats",
        ):
            require(record["collection"] == "Market", "market collection")
        if name == "kapanet-dev/kapa-market-stats":
            require(
                record["dependencies"] == ["kapanet-dev/kapa-market-data"],
                "market source",
            )
        expected_mode = (
            "read-only"
            if name == "kapanet-dev/kapa-exam-1st-difficulty"
            else "incremental"
        )
        require(record["mode"] == expected_mode, "management mode")
        deps = record["dependencies"]
        require(
            isinstance(deps, list)
            and all(
                isinstance(dep, str) and dep in EXPECTED and dep != name for dep in deps
            )
            and len(deps) == len(set(deps)),
            "dependencies",
        )
    remaining = set(profiles)
    while remaining:
        ready = {
            name
            for name in remaining
            if not remaining.intersection(profiles[name]["dependencies"])
        }
        require(ready, "cyclic dependencies")
        remaining -= ready


def generate(read=fetch):
    check_lifecycle(
        json.loads(TARGET.with_name("dataset-management.json").read_bytes())
    )
    heads = inventory(read)
    entries, manifests = [], []
    for name, (source, metadata) in EXPECTED.items():
        revision = heads[name]
        files = ("README.md", *metadata)
        inspect_repo(read, name, revision, files)
        base = "datasets/" + name
        hashes = {}
        for path in files:
            data = read(f"{base}/raw/{revision}/{path}")
            if path.endswith(".json"):
                obj = json.loads(data)
                require(isinstance(obj, dict) and obj, "invalid " + path)
            else:
                content = data.decode().strip()
                require(
                    content
                    and not content.startswith(
                        ("version https://git-lfs", "<!DOCTYPE html")
                    ),
                    "invalid README",
                )
            if path == PAIR:
                manifests.append(data)
            hashes[path] = sha256(data).hexdigest()
        entries.append(
            dict(
                id=name,
                observed_revision=revision,
                revision_url=f"https://huggingface.co/{base}/tree/{revision}",
                github_source=f"https://github.com/kapanet-dev/{source}"
                if source
                else None,
                **(
                    {"producer_type": "separate_operational_source"}
                    if source is None
                    else {}
                ),
                sha256=hashes,
            )
        )
    require(
        len(manifests) == 2 and manifests[0] == manifests[1], "mixed exam manifests"
    )
    for name, (_, metadata) in EXPECTED.items():
        inspect_repo(read, name, heads[name], ("README.md", *metadata))
    require(inventory(read) == heads, "inventory changed")
    result = dict(
        schema_version=2,
        datasets=entries,
        verified=dict(exam_manifest_path=PAIR, exam_manifests_byte_identical=True),
    )
    return (json.dumps(result, indent=2, sort_keys=True) + "\n").encode()


def refresh(target, check=False, read=fetch):
    data = generate(read)
    if target.exists() and target.read_bytes() == data:
        return
    if check:
        raise ValueError("catalog is stale")
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as stage:
        try:
            stage.write(data)
            stage.close()
            os.replace(stage.name, target)
        finally:
            Path(stage.name).unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    refresh(TARGET, parser.parse_args().check)
