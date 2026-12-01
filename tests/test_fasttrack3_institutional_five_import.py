#!/usr/bin/env python3
"""World Days Fast Track 3: real five-identity source-to-app pack contract."""
from __future__ import annotations

import copy
from datetime import date, timedelta
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tool"))

from fasttrack3_promote_institutional_five import (
    BEFORE, COHORT, EXPECTED_IDS, LANGS, STATUS, TARGET,
    article, canonical, source_review, transform,
)
from fasttrack_institutional_intake import day


def fake_runtime():
    """Generated stage fixtures, NOT claims about app main or published stories."""
    records = [{
        "id": f"legacy-fixture-{n:04d}",
        "canonicalTitleEn": f"Legacy Fixture Title {n}",
        "aliases": [], "sources": [{"tier": "A_PRIMARY", "url": "https://example.org"}],
    } for n in range(BEFORE)]
    dates = []
    current = date(2026, 1, 1)
    while current.year == 2026:
        dates.append({"date": current.isoformat(), "observanceIds": []})
        current += timedelta(days=1)
    docs = {
        "official_core.json": {
            "datasetVersion": "2026.11.30.62.ia3.1",
            "records": records, "coverage": "Fixture.",
        },
        "occurrences_2026.json": {
            "dateIndex": dates, "occurrences": [], "occurrenceCount": 0,
        },
        "origin_review_index.json": {
            "records": [
                {"observanceId": x["id"], "sourceTiers": ["A_PRIMARY"],
                 "originResearchStatus": "SOURCE_INDEX_ONLY_ORIGIN_NOT_RESEARCHED"}
                for x in records],
            "recordCount": BEFORE, "sourceCatalogCount": BEFORE,
        },
    }
    for loc in LANGS:
        docs[f"editorial_{loc}.json"] = {
            "locale": loc, "sourceLocale": "en", "datasetVersion": "2026.11.30.62.ia3.1",
            "entryCount": BEFORE,
            "entries": [
                {"observanceId": x["id"], "status": "AI_CONTEXTUAL_SIX_LOCALE"}
                for x in records],
        }
    return docs


class InstitutionalPromotionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest, cls.rows = source_review()

    def test_real_source_hash_review_and_six_originals(self):
        self.assertEqual(len(self.rows), COHORT)
        self.assertEqual({x["id"] for x in self.rows}, EXPECTED_IDS)
        for row in self.rows:
            with self.subTest(id=row["id"]):
                self.assertEqual(set(row["editorialDrafts"]), set(LANGS))
                self.assertEqual(set(row["localizedTitles"]), set(LANGS))
                self.assertEqual(
                    {day(row["recurrenceRules"][0], y) for y in (2026, 2027, 2028)},
                    {row["dateVectors"][str(y)] for y in (2026, 2027, 2028)},
                )
                for loc in LANGS:
                    article_doc = article(row, loc)
                    self.assertEqual(article_doc["origin"], row["editorialDrafts"][loc])
                    self.assertEqual(article_doc["status"], STATUS)
                    self.assertEqual(len(article_doc["waysToTakePart"]), 2)
                    self.assertFalse(article_doc["aiEditorialProvenance"]["humanSignoff"])
                self.assertEqual(
                    canonical(row)["authority"]["officiality"],
                    "OFFICIAL_UNESCO" if row["authority"]["type"] == "UNESCO"
                    else "RECOGNIZED_INSTITUTIONAL",
                )

    def test_full_real_five_source_data_through_bundled_runtime_and_idempotency(self):
        fake = fake_runtime()
        result, new = transform(fake, self.rows, self.manifest)
        self.assertEqual(new, 5)
        self.assertEqual(len(fake["official_core.json"]["records"]), BEFORE)
        self.assertEqual(len(result["official_core.json"]["records"]), TARGET)
        self.assertEqual(len(result["origin_review_index.json"]["records"]), TARGET)
        self.assertEqual(result["origin_review_index.json"]["recordCount"], TARGET)
        self.assertEqual(len(result["occurrences_2026.json"]["dateIndex"]), 365)
        self.assertEqual(len(result["occurrences_2026.json"]["occurrences"]), COHORT)
        self.assertEqual(result["official_core.json"]["datasetVersion"], "2026.12.01.2")
        for loc in LANGS:
            pack = result[f"editorial_{loc}.json"]
            self.assertEqual(pack["entryCount"], TARGET)
            entries = {item["observanceId"]: item for item in pack["entries"]}
            self.assertEqual(set(EXPECTED_IDS) & set(entries), EXPECTED_IDS)
            for rid in EXPECTED_IDS:
                self.assertEqual(entries[rid]["status"], STATUS)
                self.assertTrue(entries[rid]["origin"])
                self.assertTrue(entries[rid]["institutionalSourceUrls"])
                self.assertFalse(entries[rid]["aiEditorialProvenance"]["humanSignoff"])
        for row in self.rows:
            self.assertIn(row["id"], next(
                date_row["observanceIds"]
                for date_row in result["occurrences_2026.json"]["dateIndex"]
                if date_row["date"] == row["dateVectors"]["2026"]))
        identical, extra = transform(result, self.rows, self.manifest)
        self.assertEqual(extra, 0)
        self.assertEqual(result, identical)

    def test_semantic_alias_collision_must_fail(self):
        docs = fake_runtime()
        docs["official_core.json"]["records"][0]["aliases"] = [
            self.rows[0]["canonicalTitleEn"].lower()]
        with self.assertRaisesRegex(ValueError, "canonical or alias"):
            transform(docs, self.rows, self.manifest)

    def test_partial_import_never_overwrites_or_repairs_silently(self):
        docs = fake_runtime()
        docs["official_core.json"]["records"][0]["id"] = self.rows[0]["id"]
        with self.assertRaisesRegex(ValueError, "partial prior cohort"):
            transform(docs, self.rows, self.manifest)

    def test_separate_verified_source_year_does_not_infer_who_establishment(self):
        years = {row["id"]: row.get("introducedYear") for row in self.rows}
        self.assertEqual(years[
            "international-day-against-violence-and-bullying-at-school-including-cyberbullying"],
            2019)
        self.assertTrue(all(year is None for rid, year in years.items()
                            if rid !=
                            "international-day-against-violence-and-bullying-at-school-including-cyberbullying"))

if __name__ == "__main__":
    unittest.main(verbosity=2)
