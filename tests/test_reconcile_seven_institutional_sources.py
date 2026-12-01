#!/usr/bin/env python3
"""Seven-source archive remains research-only; date vectors and aliases are checked."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tool"))
from reconcile_seven_institutional_sources import reconcile, vectors


class SourceRecoveryTests(unittest.TestCase):
    def test_movables_2026_2027_2028(self):
        last_sunday = {"rule": "LAST_WEEKDAY", "month": 1, "day": 7}
        first_thursday = {"rule": "NTH_WEEKDAY", "month": 11, "day": 4}
        self.assertEqual(vectors(last_sunday), {
            "2026": "2026-01-25", "2027": "2027-01-31", "2028": "2028-01-30"
        })
        self.assertEqual(vectors(first_thursday), {
            "2026": "2026-11-05", "2027": "2027-11-04", "2028": "2028-11-02"
        })

    def test_canonical_title_and_alias_prevent_false_new_day(self):
        item = {"name": "Journée mondiale",
                "rule": "FIXED_DATE", "month": 3, "day": 3,
                "source": "https://www.who.int/campaigns/test",
                "status": "SOURCE_DATE_AUTHENTICATED_NOT_MERGED"}
        canonical = [{"id": "previously-known",
                      "canonicalTitleEn": "Other title",
                      "aliases": ["Journee mondiale"]}]
        x = reconcile([("WHO", item)], canonical)
        self.assertEqual(x["matchingCanonicalTitles"], 1)
        self.assertEqual(x["unmatchedSourceLeads"], 0)
        self.assertEqual(x["records"][0]["canonicalMatchingIds"], ["previously-known"])
        self.assertFalse(x["catalogUpdated"])
        self.assertFalse(x["publicationAuthorized"])

    def test_unknown_title_is_not_automatically_published(self):
        item = {"name": "Synthetic Unknown Day",
                "rule": "FIXED_DATE", "month": 1, "day": 7,
                "source": "https://www.unesco.org/en/days/fixture",
                "status": "SOURCE_DATE_AUTHENTICATED_NOT_MERGED"}
        result = reconcile([("UNESCO", item)], [])
        self.assertEqual(result["unmatchedSourceLeads"], 1)
        self.assertFalse(result["records"][0]["storyPublishedByThisTool"])
        self.assertEqual(result["records"][0]["status"], "SOURCE_LEAD_REQUIRES_INDEPENDENT_IDENTITY_REVIEW")

    def test_draft_promotion_status_blocks(self):
        row = {"name": "Synthetic", "rule": "FIXED_DATE",
               "month": 7, "day": 1, "source": "https://www.who.int/test",
               "status": "APPROVED"}
        with self.assertRaises(ValueError):
            reconcile([("WHO", row)], [])

    def test_duplicate_source_lead_blocked(self):
        row = {"name": "World Hearing Day", "rule": "FIXED_DATE",
               "month": 3, "day": 3, "source": "https://www.who.int/test",
               "status": "SOURCE_DATE_AUTHENTICATED_NOT_MERGED"}
        with self.assertRaises(ValueError):
            reconcile([("WHO", row), ("WHO", row)], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
