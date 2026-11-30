#!/usr/bin/env python3
"""Source-locked semantic regressions for final five documented Qwen factual HOLDS."""
import json
import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
LANGS = ("en", "it", "es", "fr", "de", "pt")
YEAR = re.compile(r"(?<!\d)[1-9]\d{2,3}(?!\d)")
BANNED = ("Jamaa bin", "Karađorđevo", "Orashchev", "Kravec",
          "British-Malay", "Ministry of the Presidency")


class FinalFiveSemanticGate(unittest.TestCase):
    def test_primary_anchors_country_and_years(self):
        expected = {
            "qa": ({"1878"}, "12-18", "QA"),
            "rs": ({"1804", "1835"}, "02-15", "RS"),
            "sd": ({"1956"}, "01-01", "SD"),
            "sn": ({"1960"}, "04-04", "SN"),
            "td": ({"1960"}, "08-11", "TD"),
        }
        for id, (years, date, country) in expected.items():
            path = ROOT / "data/editorial/waves/curated_428_wave02_sources" / (
                f"fasttrack_bulk_{id}-dfat-national-day.json")
            src = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(src["country"], country)
            self.assertEqual(src["date"], date)
            self.assertIsNone(src["documentedIntroductionYear"])
            self.assertEqual(src["scopeDecision"]["state"], "HOLD")
            self.assertEqual(set(src["narratives"]), set(LANGS))
            self.assertGreaterEqual(len(src["sourceEvidence"]), 2)
            for loc, content in src["narratives"].items():
                with self.subTest(id=id, locale=loc):
                    self.assertGreaterEqual(len(content.strip()), 165)
                    self.assertEqual(set(YEAR.findall(content)), years)
                    self.assertFalse(any(bad.casefold() in content.casefold()
                                         for bad in BANNED))
                    if id == "qa":
                        self.assertIn("Jassim bin Mohammed bin Thani", content)
                    if id == "rs":
                        self.assertIn("Orašac", content)
                        self.assertIn("Kragujevac", content)
            for lead in src["sourceEvidence"]:
                self.assertEqual(urlsplit(lead["url"]).scheme, "https")
                self.assertEqual(lead["verificationStatus"],
                                 "PRIMARY_INSTITUTIONAL_WEB_REVIEW")
                self.assertGreaterEqual(len(lead["claim"]), 55)

    def test_senegal_federation_history_not_independence_date(self):
        src = json.loads((ROOT / "data/editorial/waves/curated_428_wave02_sources" /
                          "fasttrack_bulk_sn-dfat-national-day.json").read_text())
        en = src["narratives"]["en"]
        for day in ("4 April 1960", "20 June 1960", "20 August 1960"):
            self.assertIn(day, en)
        self.assertIn("Federation", en)
        self.assertIn("20 août 1960", src["narratives"]["fr"])

    def test_sudan_is_anglo_egyptian_not_other_condominium(self):
        src = json.loads((ROOT / "data/editorial/waves/curated_428_wave02_sources" /
                          "fasttrack_bulk_sd-dfat-national-day.json").read_text())
        self.assertIn("Anglo-Egyptian", src["narratives"]["en"])
        self.assertIn("Britain and Egypt", src["narratives"]["en"])


if __name__ == "__main__":
    unittest.main()
