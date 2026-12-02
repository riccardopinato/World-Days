#!/usr/bin/env python3
"""Contract tests for bounded multi-batch research, without remote IO or publishing."""
import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tool"))
from fasttrack_institutional_batch_runner import evaluate, market_codes_from_text


def example(i):
    title = f"Synthetic Research-only Day {i}"
    url = f"https://www.unesco.org/en/days/synthetic-{i}"
    return {
        "id": f"synthetic-review-{i}",
        "canonicalTitleEn": title,
        "aliases": [],
        "scope": "GLOBAL",
        "country": None,
        "authority": {"name": "Synthetic Research Entity", "type": "UNESCO",
                      "officiality": "OFFICIAL_UNESCO"},
        "sourceReviewedOn": "2026-11-30",
        "localizedTitles": {key: title for key in ("en", "it", "es", "fr", "de", "pt")},
        "recurrenceRules": [{"kind": "FIXED_DATE", "month": 4, "day": 4}],
        "dateVectors": {str(year): f"{year}-04-04" for year in (2026, 2027, 2028)},
        "attestations": [{"url": url, "publisher": "Synthetic Test Only",
                          "originId": f"non-real-origin-{i}",
                          "eventExcerpt": "Synthetic QA fixture, not a calendar source",
                          "sourceClass": "PRIMARY_ORIGINATOR",
                          "reportedDate": "2026-04-04"}],
        "annualRuleEvidenceUrl": url,
        "identityReviewed": True,
        "identityEvidenceUrl": url,
        "introducedYear": None,
    }


def pack(name, rows):
    return {"schemaVersion": 1, "batchId": name, "count": len(rows),
            "records": rows}


CANONICAL = [{"id": "test-existing-host",
              "canonicalTitleEn": "An Existing Fixture",
              "sources": [{"tier": "A_PRIMARY",
                           "url": "https://www.unesco.org/en/days/existing"}]}]


def run(items, workers=4):
    return evaluate(items, CANONICAL, set(), workers)


class InstitutionalMultiBatchTests(unittest.TestCase):
    def test_two_full_bounded_batches_of_fifty(self):
        result = run([("second.json", pack("second-batch", [example(i) for i in range(50, 100)])),
                      ("first.json", pack("first-batch", [example(i) for i in range(50)]))])
        self.assertEqual(result["recordCount"], 100)
        self.assertEqual(result["researchReviewable"], 100)
        self.assertEqual(result["blocked"], 0)
        self.assertEqual(result["batchCount"], 2)
        self.assertFalse(result["publicationAuthorized"])
        self.assertFalse(result["humanCertified"])
        self.assertFalse(result["runtimeChanged"])
        self.assertFalse(result["sourceClaimsIndependentlyVerified"])
        self.assertEqual([x["input"] for x in result["batches"]], ["first.json", "second.json"])

    def test_cross_batch_duplicate_id_blocks_both(self):
        a, b = example(1), example(1)
        b["canonicalTitleEn"] = "Different Synthetic Title"
        b["localizedTitles"] = {k: b["canonicalTitleEn"] for k in b["localizedTitles"]}
        result = run([("a", pack("a", [a])), ("b", pack("b", [b]))])
        self.assertEqual(result["blocked"], 2)
        self.assertEqual(result["crossBatchIdCollisions"], 2)
        for batch in result["batches"]:
            self.assertIn("CROSS_BATCH_DUPLICATE_ID", batch["records"][0]["blockers"])

    def test_cross_batch_accent_and_alias_collision_both_blocked(self):
        a, b = example(1), example(2)
        a["aliases"] = ["Journee mondiale de synthese"]
        b["canonicalTitleEn"] = "Journée mondiale de synthèse"
        b["localizedTitles"] = {k: b["canonicalTitleEn"] for k in b["localizedTitles"]}
        result = run([("a", pack("a", [a])), ("b", pack("b", [b]))])
        self.assertEqual(result["blocked"], 2)
        for batch in result["batches"]:
            self.assertIn("CROSS_BATCH_TITLE_ALIAS_COLLISION", batch["records"][0]["blockers"])

    def test_one_invalid_batch_keeps_others_processed_without_publication(self):
        result = run([("good", pack("good", [example(1)])),
                      ("bad", pack("bad", [example(i) for i in range(51)]))])
        self.assertEqual(result["recordCount"], 1)
        self.assertEqual(result["invalidBatches"], 1)
        self.assertEqual(result["batches"][0]["batchStatus"], "BLOCKED_BATCH")
        self.assertEqual(result["researchReviewable"], 1)
        self.assertFalse(result["publicationAuthorized"])

    def test_empty_template_is_a_safe_zero_record_batch(self):
        result = run([("template.json", pack("empty-template", []))])
        self.assertEqual(result["recordCount"], 0)
        self.assertEqual(result["invalidBatches"], 0)
        self.assertEqual(result["batches"][0]["batchStatus"], "RESEARCH_REPORT_ONLY")

    def test_national_market_allowlist_extract_matches_real_donor(self):
        sample = "MarketOption('IT', 'Italy'), MarketOption('US', 'United States')"
        self.assertEqual(market_codes_from_text(sample), {"IT", "US"})

    def test_unhashable_record_id_isolated_instead_of_aborting_all_batches(self):
        bad = example(7)
        bad["id"] = {"untrusted": "record"}
        result = run([("a-good", pack("a-good", [example(1)])),
                      ("b-bad", pack("b-bad", [bad]))])
        self.assertEqual(result["recordCount"], 2)
        self.assertEqual(result["researchReviewable"], 1)
        self.assertEqual(result["blocked"], 1)
        self.assertEqual(result["invalidBatches"], 0)
        self.assertIn("BAD_ID", result["batches"][1]["records"][0]["blockers"])
        self.assertFalse(result["publicationAuthorized"])

    def test_worker_count_and_duplicate_input_files_fail_closed(self):
        items = [("a", pack("same-a", [example(1)]))]
        with self.assertRaises(ValueError):
            run(items, workers=0)
        with self.assertRaises(ValueError):
            run(items, workers=9)
        with self.assertRaises(ValueError):
            run(items * 2)
        with self.assertRaises(ValueError):
            run(items * 101)

    def test_100_file_campaign_and_eight_workers_remains_read_only(self):
        # Admission limit increased 20 -> 100 * 50; each individual donor
        # input still enforces 50. Empty packs exercise bounded coordination
        # without inventing 5,000 independently sourced real-world days.
        entries = [(f"{i:03d}.json", pack(f"research-{i:03d}", []))
                   for i in range(100)]
        result = run(entries, workers=8)
        self.assertEqual(result["batchCount"], 100)
        self.assertEqual(result["recordCount"], 0)
        self.assertEqual(result["invalidBatches"], 0)
        self.assertFalse(result["publicationAuthorized"])
        with self.assertRaises(ValueError):
            run(entries + [("extra.json", pack("extra", []))], workers=8)

    def test_deterministic_results_across_worker_counts_and_input_order(self):
        entries = [("b", pack("batch-b", [example(2)])),
                   ("a", pack("batch-a", [example(1)]))]
        a = run(copy.deepcopy(entries), workers=1)
        b = run(list(reversed(copy.deepcopy(entries))), workers=4)
        self.assertEqual(a, b)

    def test_editorial_claim_cannot_upgrade_research_gate(self):
        record = example(1)
        record["editorialApproval"] = {"status": "QUALIFIED_APPROVED",
                                       "reviewer": "Synthetic Reviewer",
                                       "evidenceUrl": "https://www.unesco.org/en/days/synthetic-1"}
        result = run([("a", pack("one", [record]))])
        self.assertEqual(result["researchReviewable"], 1)
        row = result["batches"][0]["records"][0]
        self.assertEqual(row["status"], "RESEARCH_REVIEWABLE")
        self.assertFalse(row["humanCertified"])
        self.assertFalse(row["runtimePublished"])
        self.assertFalse(result["publicationAuthorized"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
