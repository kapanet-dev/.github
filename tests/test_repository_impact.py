# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RepositoryImpactTests(unittest.TestCase):
    def test_default_template_reaches_current_guides(self):
        template = (ROOT / "PULL_REQUEST_TEMPLATE.md").read_text(encoding="utf-8")
        url = "https://github.com/kapanet-dev/.github/blob/main/CONVENTIONS.md"
        self.assertIn(f"{url}#repository-impact", template)
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("](CONVENTIONS.md#repository-impact)", agents)
        rules = (ROOT / "CONVENTIONS.md").read_text(encoding="utf-8")
        anchor = '<a id="repository-impact"></a>'
        self.assertEqual(rules.count(anchor), 1)
        section = rules.split(anchor)[1].split("\n## ")[0]
        for guide in (
            "docs/architecture.md",
            "docs/classification.md",
            "docs/reference-refresh.md",
        ):
            with self.subTest(guide=guide):
                self.assertIn(f"]({guide})", section)
                self.assertTrue((ROOT / guide).is_file())
