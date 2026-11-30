#!/usr/bin/env python3
"""Fail closed if Qwen mistranslates institutions or swaps Caribbean states."""
import json
import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
LANGS = ("en", "it", "es", "fr", "de", "pt")
YEAR = re.compile(r"(?<!\d)(?:18|19|20)\d{2}(?!\d)")


class EgyptDominicaSourceReviewedTests(unittest.TestCase):
    def test_six_locale_country_institution_and_dates(self):
        for country, years, expected_date, tokens in [
            ("dm", {"1978"}, "11-03",
             {"en": "Dominica", "it": "Dominica", "es": "Dominica",
              "fr": "Dominique", "de": "Dominica", "pt": "Dominica"}),
            ("eg", {"1952", "1953"}, "07-23",
             {"en": "Egypt", "it": "Egitto", "es": "Egipto",
              "fr": "Égypte", "de": "Ägypten", "pt": "Egito"})
        ]:
            src = json.loads((ROOT / "data/editorial/waves/curated_428_wave02_sources" /
                              f"fasttrack_bulk_{country}-dfat-national-day.json").read_text())
            self.assertEqual(src["date"], expected_date)
            self.assertEqual(src["scopeDecision"]["state"], "HOLD")
            self.assertEqual(set(src["narratives"]), set(LANGS))
            self.assertIsNone(src["documentedIntroductionYear"])
            for lang, content in src["narratives"].items():
                with self.subTest(country=country, locale=lang):
                    self.assertGreaterEqual(len(content.strip()), 165)
                    self.assertEqual(set(YEAR.findall(content)), years)
                    self.assertIn(tokens[lang].casefold(), content.casefold())
                    self.assertNotIn("General Intelligence Agency", content)
                    self.assertNotIn("République dominicaine de la Communauté", content)
                    self.assertNotIn("México", content)
            for s in src["sourceEvidence"]:
                self.assertEqual(urlsplit(s["url"]).scheme, "https")
                self.assertEqual(s["verificationStatus"], "PRIMARY_INSTITUTIONAL_WEB_REVIEW")

    def test_event_and_legal_name_are_distinguished(self):
        dm = json.loads((ROOT / "data/editorial/waves/curated_428_wave02_sources" /
                         "fasttrack_bulk_dm-dfat-national-day.json").read_text())
        eg = json.loads((ROOT / "data/editorial/waves/curated_428_wave02_sources" /
                         "fasttrack_bulk_eg-dfat-national-day.json").read_text())
        self.assertIn("Dominican Republic", dm["narratives"]["en"])
        self.assertIn("Commonwealth of Dominica", dm["narratives"]["en"])
        self.assertIn("3 November 1978", dm["narratives"]["en"])
        self.assertIn("State Information Service", eg["narratives"]["en"])
        self.assertIn("18 June 1953", eg["narratives"]["en"])
        self.assertIn("23 July 1952", eg["narratives"]["en"])


if __name__ == "__main__":
    unittest.main()
