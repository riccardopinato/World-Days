#!/usr/bin/env python3
"""Five primary-institution source leads: six-localized research, NOT published days."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tool"))
from fasttrack_institutional_intake import day

SOURCE = ROOT / "data/intake/fasttrack_institutional_five_source_verified_20261201.json"
LANGS = {"en", "it", "es", "fr", "de", "pt"}
EXPECTED = {
    "world-hand-hygiene-day": ("2026-05-05", "2027-05-05", "2028-05-05"),
    "world-rabies-day": ("2026-09-28", "2027-09-28", "2028-09-28"),
    "world-polio-day": ("2026-10-24", "2027-10-24", "2028-10-24"),
    "world-leprosy-day": ("2026-01-25", "2027-01-31", "2028-01-30"),
    "international-day-against-violence-and-bullying-at-school-including-cyberbullying":
        ("2026-11-05", "2027-11-04", "2028-11-02"),
}


class FiveInstitutionalSourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.batch = json.loads(SOURCE.read_text(encoding="utf-8"))

    def test_exact_five_source_leads_not_synthetic_publication(self):
        batch = self.batch
        self.assertEqual(batch["mode"], "SOURCE_RESEARCH_ONLY_NOT_FOR_AUTOMATIC_CATALOG_PUBLICATION")
        self.assertEqual(batch["count"], len(batch["records"]))
        self.assertEqual(batch["count"], 5)
        self.assertEqual({r["id"] for r in batch["records"]}, set(EXPECTED))
        self.assertEqual(batch["locales"], ["en", "it", "es", "fr", "de", "pt"])
        self.assertFalse(batch["publicationAuthorized"])
        self.assertFalse(batch["humanCertified"])
        self.assertFalse(batch["runtimeChanged"])

    def test_exact_2026_2028_date_vectors(self):
        for row in self.batch["records"]:
            with self.subTest(id=row["id"]):
                rule, = row["recurrenceRules"]
                self.assertEqual(tuple(day(rule, year) for year in (2026, 2027, 2028)),
                                 EXPECTED[row["id"]])
                self.assertEqual(tuple(row["dateVectors"][str(year)] for year in (2026, 2027, 2028)),
                                 EXPECTED[row["id"]])
                self.assertEqual(row["attestations"][0]["reportedDate"], EXPECTED[row["id"]][0])

    def test_six_localized_titles_and_stories_are_drafts(self):
        for row in self.batch["records"]:
            with self.subTest(id=row["id"]):
                self.assertEqual(set(row["localizedTitles"]), LANGS)
                self.assertEqual(set(row["editorialDrafts"]), LANGS)
                self.assertEqual(row["localizedTitles"]["en"], row["canonicalTitleEn"])
                self.assertEqual(row["editorialDrafts"]["en"], row["editorialOriginEn"])
                self.assertIn("QA_PENDING_NOT_PUBLISHED", row["editorialDraftStatus"])
                for lang in LANGS:
                    self.assertGreater(len(row["localizedTitles"][lang].strip()), 8)
                    self.assertGreater(len(row["editorialDrafts"][lang].strip()), 120)
                self.assertEqual(row["introducedYear"], 2019 if row["authority"]["type"]=="UNESCO" else None)
                if row["introducedYear"] is not None:
                    self.assertIn("unesco.org", row["introducedYearSource"])

    def test_authority_truth_not_falsely_un_mandated(self):
        for row in self.batch["records"]:
            with self.subTest(id=row["id"]):
                self.assertEqual(row["scope"], "GLOBAL")
                self.assertIsNone(row["country"])
                self.assertTrue(row["identityReviewed"])
                self.assertTrue(row["sourceReviewedOn"])
                self.assertTrue(row["annualRuleEvidenceUrl"].startswith("https://"))
                self.assertTrue(row["attestations"][0]["url"].startswith("https://"))
                if row["authority"]["type"]=="WHO":
                    self.assertEqual(row["authority"]["officiality"], "RECOGNIZED_INSTITUTIONAL")
                else:
                    self.assertEqual(row["authority"]["officiality"], "OFFICIAL_UNESCO")
                self.assertNotIn("editorialApproval", row)


if __name__ == "__main__":
    unittest.main(verbosity=2)
