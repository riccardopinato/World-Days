#!/usr/bin/env python3
"""World Days Fast Track 3.0 source-only, date, locale and collision tests."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tool"))
from fasttrack_ia3_source58 import screen, IDS
from fasttrack_institutional_intake import day

B = ROOT / "data/discovery/discovery_backlog.json"
IT = ROOT / "data/titles/it.json"
U = ROOT / "data/intake/fasttrack_ia3_unesco_new_two_20261201.json"


class SourceOnlyIA3(unittest.TestCase):
    def test_58_distinct_source_research_ids(self):
        backlog = json.loads(B.read_text(encoding="utf-8"))
        titles = json.loads(IT.read_text(encoding="utf-8"))["titles"]
        report = screen(backlog, {"records": []}, titles)
        self.assertEqual(len(IDS), 58)
        self.assertEqual(len(set(IDS)), 58)
        self.assertEqual(report["researchTargets"], 58)
        self.assertEqual(report["newDaysAdmitted"], 0)
        self.assertFalse(report["publicationAuthorized"])
        self.assertTrue(all(x["status"].startswith("HOLD_") for x in report["rows"]))
        self.assertTrue(all(not x["publicationAuthorized"] for x in report["rows"]))

    def test_fail_closed_exact_translation_collision(self):
        backlog = json.loads(B.read_text(encoding="utf-8"))
        titles = json.loads(IT.read_text(encoding="utf-8"))["titles"]
        first = next(x for x in backlog["items"] if x["candidateId"] == IDS[0])
        report = screen(backlog, {"records": [{
            "id": "existing-identity", "canonicalTitleEn": "Other title",
            "aliases": [], "localizedTitles": {"it": first["rawTitlesIt"][0]}
        }]}, titles)
        self.assertEqual(report["exactNameCollisions"], 1)
        self.assertEqual(report["rows"][0]["status"], "HOLD_EXACT_CATALOG_NAME_COLLISION")

    def test_two_unesco_primary_leads_and_six_original_drafts(self):
        batch = json.loads(U.read_text(encoding="utf-8"))
        self.assertEqual(batch["count"], 2)
        self.assertEqual(len(batch["records"]), 2)
        self.assertFalse(batch["publicationAuthorized"])
        self.assertFalse(batch["runtimeChanged"])
        expected = {"world-greek-language-day": (2, 9),
                    "international-taijiquan-day": (3, 21)}
        self.assertEqual({x["id"] for x in batch["records"]}, set(expected))
        langs = {"en", "it", "es", "fr", "de", "pt"}
        for row in batch["records"]:
            with self.subTest(id=row["id"]):
                m, d = expected[row["id"]]
                self.assertEqual(row["introducedYear"], 2025)
                self.assertEqual(row["authority"]["officiality"], "OFFICIAL_UNESCO")
                self.assertEqual(set(row["localizedTitles"]), langs)
                self.assertEqual(set(row["editorialDrafts"]), langs)
                self.assertEqual(row["editorialOriginEn"], row["editorialDrafts"]["en"])
                self.assertEqual(row["editorialDraftStatus"],
                                 "DRAFT_QA_PENDING_NOT_PUBLISHED")
                for lang in langs:
                    self.assertGreater(len(row["editorialDrafts"][lang]), 120)
                    self.assertTrue(row["localizedTitles"][lang].strip())
                for y in (2026, 2027, 2028):
                    self.assertEqual(day(row["recurrenceRules"][0], y),
                                     row["dateVectors"][str(y)])
                    self.assertEqual(row["dateVectors"][str(y)],
                                     f"{y}-{m:02d}-{d:02d}")
                self.assertTrue(all("unesco.org" in x["url"]
                                    for x in row["attestations"]))


if __name__ == "__main__":
    unittest.main()
