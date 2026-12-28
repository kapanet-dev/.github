# SPDX-License-Identifier: AGPL-3.0-only
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "refresh_datasets.py"
spec = importlib.util.spec_from_file_location("refresh_datasets", SCRIPT)
catalog = importlib.util.module_from_spec(spec)
spec.loader.exec_module(catalog)


class CatalogTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.target = Path(tmp.name) / "catalog.json"
        self.target.write_bytes(b"old")
        self.rows = []
        self.responses = {}
        for name, (_, files) in catalog.EXPECTED.items():
            row = dict(id=name, sha="a" * 40, private=False, gated=False)
            self.rows.append(row)
            paths = ["README.md", *files]
            self.responses["api/datasets/" + name] = dict(
                row, siblings=[dict(rfilename=p) for p in paths]
            )
            for path in paths:
                self.responses[f"datasets/{name}/raw/{row['sha']}/{path}"] = b'{"ok":1}'
        self.responses[catalog.LIST] = self.rows
        self.first = "api/datasets/" + self.rows[0]["id"]

    def read(self, path):
        value = self.responses[path]
        return value if isinstance(value, bytes) else json.dumps(value).encode()

    def rejected(self):
        with self.assertRaises(ValueError):
            catalog.refresh(self.target, read=self.read)
        self.assertEqual(self.target.read_bytes(), b"old")

    def test_stable_and_check(self):
        with self.assertRaises(ValueError):
            catalog.refresh(self.target, True, self.read)
        self.assertEqual(self.target.read_bytes(), b"old")
        catalog.refresh(self.target, read=self.read)
        self.assertEqual(len(json.loads(self.target.read_bytes())["datasets"]), 10)
        self.rows.reverse()
        with patch.object(catalog.os, "replace", side_effect=AssertionError):
            catalog.refresh(self.target, True, self.read)
            catalog.refresh(self.target, read=self.read)

    def test_extra_dataset_is_rejected(self):
        self.rows.append(dict(self.rows[0], id="kapanet-dev/extra"))
        self.rejected()
        self.rows[-1] = self.rows[0]
        self.rejected()

    def test_operational_sources(self):
        from hashlib import sha256

        names = [
            "kapanet-dev/kosis-stats",
            "kapanet-dev/kapa-official-prices-standard-land",
            "kapanet-dev/kapa-official-prices-standard-house",
            "kapanet-dev/kapa-official-prices-apartment",
        ]
        for name in names:
            self.responses[f"datasets/{name}/raw/{'a' * 40}/manifest.json"] = (
                json.dumps({"fixture": name}).encode()
            )
        result = json.loads(catalog.generate(self.read))
        self.assertEqual(result["schema_version"], 2)
        entries = result["datasets"]
        difficulty = next(e for e in entries if e["id"].endswith("-1st-difficulty"))
        self.assertEqual(
            difficulty["github_source"], "https://github.com/kapanet-dev/kapa_exam"
        )
        self.assertEqual(set(difficulty["sha256"]), {"README.md"})
        self.assertEqual([e["id"] for e in entries[6:]], names)
        for e in entries[:6]:
            self.assertTrue(
                e["github_source"].startswith("https://github.com/kapanet-dev/")
            )
        for e in entries[6:]:
            self.assertIsNone(e["github_source"])
            self.assertEqual(e["producer_type"], "separate_operational_source")
            base = f"datasets/{e['id']}/raw/{'a' * 40}/"
            self.assertEqual(
                e["sha256"],
                {
                    p: sha256(self.read(base + p)).hexdigest()
                    for p in ("README.md", "manifest.json")
                },
            )

    def test_root_manifest_required(self):
        name = "kapanet-dev/kosis-stats"
        key = f"datasets/{name}/raw/{'a' * 40}/manifest.json"
        for value in (b"{}", b"[]", b"invalid"):
            self.responses[key] = value
            self.rejected()
        self.responses[key] = b'{"ok":1}'
        self.responses["api/datasets/" + name]["siblings"].pop()
        self.rejected()

    def test_inventory(self):
        row = self.rows.pop()
        self.rejected()
        self.rows.append(dict(row, id="kapanet-dev/unknown"))
        self.rejected()
        self.rows[-1] = dict(row, private=True)
        self.rejected()

    def test_metadata(self):
        files = self.responses[self.first]["siblings"]
        files.pop()
        self.rejected()
        files.append(dict(rfilename="new-manifest.json"))
        self.rejected()

    def test_changed_head(self):
        original = self.read

        def changing(path):
            data = original(path)
            if path == self.first:
                self.responses[path]["sha"] = "b" * 40
            return data

        self.read = changing
        self.rejected()

    def test_equal_json_different_bytes(self):
        path = next(p for p in self.responses if p.endswith(catalog.PAIR))
        self.responses[path] += b"\n"
        self.rejected()

    def test_replace_failure(self):
        with patch.object(catalog.os, "replace", side_effect=OSError):
            with self.assertRaises(OSError):
                catalog.refresh(self.target, read=self.read)
        self.assertEqual(list(self.target.parent.iterdir()), [self.target])
        self.assertEqual(self.target.read_bytes(), b"old")


class ManagementTests(unittest.TestCase):
    def test_registration_and_dependencies(self):
        profiles = json.loads(
            catalog.TARGET.with_name("dataset-management.json").read_bytes()
        )
        catalog.check_lifecycle(profiles)
        ids = [r["id"] for r in json.loads(catalog.TARGET.read_bytes())["datasets"]]
        self.assertCountEqual(ids, list(profiles))
        with self.assertRaises(ValueError):
            catalog.check_lifecycle({})
        for name, field, value in [
            ("kapa-market-data", "dependencies", ["kapanet-dev/kapa-market-stats"]),
            ("kapa-market-data", "unit", " "),
            ("kapa-exam-1st-difficulty", "mode", "incremental"),
            ("kosis-stats", "collection", "Exams"),
            ("kapa-market-stats", "dependencies", []),
        ]:
            with self.subTest(name=name, field=field), self.assertRaises(ValueError):
                key = "kapanet-dev/" + name
                catalog.check_lifecycle(
                    {**profiles, key: {**profiles[key], field: value}}
                )
