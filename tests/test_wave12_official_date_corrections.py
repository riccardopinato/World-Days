"""Ensure four national-government corrections never rewrite the source DFAT archive."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tool"))
from market_wave12 import load_wave12
from market_expansion import build_expansion_records, reviewed_wave12_date_corrections


class NationalSourceDateCorrectionTest(unittest.TestCase):
    def test_primary_sources_override_only_four_explicit_diplomatic_dates(self):
        corrections = reviewed_wave12_date_corrections()
        self.assertEqual(len(corrections), 4)
        legacy = {row["id"]: row for row in load_wave12()}
        catalog = {row["id"]: row for row in build_expansion_records()}
        for oid, correction in corrections.items():
            self.assertEqual(legacy[oid]["recurrenceRules"], [correction["originalRule"]])
            self.assertEqual(catalog[oid]["recurrenceRules"], [correction["correctedRule"]])
            self.assertTrue(any(
                item["url"] == correction["officialSourceUrl"]
                for item in catalog[oid]["sources"]
            ))
            self.assertEqual(catalog[oid]["countries"], [correction["country"]])
        self.assertEqual(catalog["rw-dfat-national-day"]["recurrenceRules"], [
            {"kind": "FIXED_DATE", "month": 7, "day": 4}
        ])


if __name__ == "__main__":
    unittest.main()
