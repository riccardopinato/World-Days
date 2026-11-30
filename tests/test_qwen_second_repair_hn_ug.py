#!/usr/bin/env python3
"""Regression safety for the next Qwen source-review batch and 10-source triage."""
import json
import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
LANGS = ("en", "it", "es", "fr", "de", "pt")
YEAR = re.compile(r"(?<!\\d)(?:18|19|20)\\d{2}(?!\\d)")


class QwenNextEditorialBatchTests(unittest.TestCase):
    def test_honduras_uganda_locale_history_and_institution(self):
        expected = {
            "hn": ({"1821"}, "09-15", {"en": "Honduras", "it": "Honduras",
                   "es": "Honduras", "fr": "Honduras",
                   "de": "Honduras", "pt": "Honduras"}),
            "ug": ({"1962"}, "10-09", {"en": "Uganda", "it": "Uganda",
                   "es": "Uganda", "fr": "Ouganda",
                   "de": "Uganda", "pt": "Uganda"}),
        }
        for country, (years, date, tokens) in expected.items():
            src = json.loads((ROOT / "data/editorial/waves/curated_428_wave02_sources" /
                              f"fasttrack_bulk_{country}-dfat-national-day.json").read_text())
            self.assertEqual(src["date"], date)
            self.assertEqual(set(src["narratives"]), set(LANGS))
            self.assertTrue(src["scopeDecision"]["state"] == "HOLD")
            for loc, content in src["narratives"].items():
                with self.subTest(country=country, locale=loc):
                    self.assertGreaterEqual(len(content.strip()), 165)
                    self.assertIn(tokens[loc].casefold(), content.casefold())
                    self.assertEqual(set(YEAR.findall(content)), years)
                    self.assertNotIn("18. Juli", content)
                    self.assertNotIn("Cara-Amérique", content)
            for evidence in src["sourceEvidence"]:
                self.assertEqual(urlsplit(evidence["url"]).scheme, "https")

    def test_secondary_qwen_primary_leads_are_a_hold_not_a_release(self):
        triage = json.loads((ROOT / "data/editorial/reviews" /
                             "qwen_secondary_10_primary_leads_20261130.json").read_text())
        self.assertEqual(len(triage["records"]), 10)
        self.assertEqual(len({r["id"] for r in triage["records"]}), 10)
        self.assertFalse(triage["publicationAuthorized"])
        self.assertTrue(triage["researchOnly"])
        self.assertEqual(triage["records"][6]["id"], "np-dfat-national-day")
        for record in triage["records"]:
            self.assertTrue(record["reviewStatus"].startswith("HOLD_"))
            self.assertFalse(record["runtimePublishedByThisTriage"])
            self.assertFalse(record["primarySourceVerifiedForWholeNarrative"])
            self.assertEqual(urlsplit(record["institutionalLead"]["url"]).scheme,
                             "https")


if __name__ == "__main__":
    unittest.main()
