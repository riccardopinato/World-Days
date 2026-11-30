#!/usr/bin/env python3
"""Regression gate for the five additional institutional original Qwen pilots."""
import json
import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
LANGS = ("en", "it", "es", "fr", "de", "pt")
YEAR = re.compile(r"(?<!\d)[1-9]\d{2,3}(?!\d)")


class PilotOriginalFiveSourceTest(unittest.TestCase):
    def test_six_locale_country_date_and_source_history(self):
        expected = {
            "bb": ({"1966", "2021"}, "11-30", "BB", 3),
            "cm": ({"1972"}, "05-20", "CM", 4),
            "gm": ({"1965", "1970"}, "02-18", "GM", 4),
            "mu": ({"1968", "1992"}, "03-12", "MU", 4),
            "pk": ({"1940", "1947", "1956"}, "03-23", "PK", 4),
        }
        for prefix, (years, date, country, cohort) in expected.items():
            src = json.loads((ROOT / "data/editorial/waves/curated_428_wave02_sources" /
                              f"fasttrack_bulk_{prefix}-dfat-national-day.json").read_text())
            self.assertEqual((src["country"], src["date"], src["cohort"]), (country, date, cohort))
            self.assertEqual(src["scopeDecision"]["state"], "HOLD")
            self.assertIsNone(src["documentedIntroductionYear"])
            self.assertEqual(set(src["narratives"]), set(LANGS))
            self.assertGreaterEqual(len(src["sourceEvidence"]), 2)
            for loc, content in src["narratives"].items():
                with self.subTest(prefix=prefix, locale=loc):
                    self.assertGreaterEqual(len(content.strip()), 165)
                    self.assertEqual(set(YEAR.findall(content)), years)
            for lead in src["sourceEvidence"]:
                self.assertEqual(urlsplit(lead["url"]).scheme, "https")
                self.assertEqual(lead["verificationStatus"],
                                 "PRIMARY_INSTITUTIONAL_WEB_REVIEW")

    def test_independence_distinct_from_republic_and_national_day(self):
        for prefix in ("bb", "gm", "mu", "pk"):
            src = json.loads((ROOT / "data/editorial/waves/curated_428_wave02_sources" /
                              f"fasttrack_bulk_{prefix}-dfat-national-day.json").read_text())
            self.assertIn("independence", src["narratives"]["en"].lower())
        cm = json.loads((ROOT / "data/editorial/waves/curated_428_wave02_sources" /
                         "fasttrack_bulk_cm-dfat-national-day.json").read_text())
        self.assertIn("referendum", cm["narratives"]["en"].lower())
        self.assertIn("unitary", cm["narratives"]["en"].lower())
        pk = json.loads((ROOT / "data/editorial/waves/curated_428_wave02_sources" /
                         "fasttrack_bulk_pk-dfat-national-day.json").read_text())
        self.assertIn("Lahore Resolution", pk["narratives"]["en"])
        self.assertIn("14 August 1947", pk["narratives"]["en"])


if __name__ == "__main__":
    unittest.main()
