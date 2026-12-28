"""Regression gates for source-locked semantic repair and monotonic review."""
import copy
import unittest

from test_gold_history_qwen_contract import ES, sample
from test_merge_gold_history_review import ledger
from tool.fasttrack_qwen_gold_history import QA
from tool.repair_gold_history_semantic import (
    MODE, defects, issue, reconcile,
)


def packet(source, locale, corrections):
    source_ids = {row["observanceId"]: row for row in source["records"]}
    return {
        "schemaVersion": 1, "mode": MODE, "locale": locale,
        "sourceMainSha": "0f343468d99d5f37f8741d9ee839d82189922769",
        "sourceCatalogVersion": "2026.12.01.4",
        "publicationAuthorized": False, "runtimePublished": False,
        "humanCertified": False,
        "records": [
            {
                "observanceId": rid, "locale": locale,
                "sourceSha256": source_ids[rid]["researchInputSha256"],
                "status": QA, "translation": text,
                "runtimePublished": False, "humanCertified": False,
            }
            for rid, text in corrections.items()
        ],
    }


class SemanticRepairTests(unittest.TestCase):
    def test_defects_exclude_already_independently_passing_locale(self):
        src = sample()
        old = ledger(src, first_pass=True)
        requested = defects(src, old, "es")
        self.assertEqual(len(requested), 99)
        self.assertNotEqual(requested[0][0]["observanceId"], src["records"][0]["observanceId"])

    def test_repair_increments_without_erasing_prior_structural_pass(self):
        src = sample()
        old = ledger(src, first_pass=True)
        second = src["records"][1]["observanceId"]
        fresh = packet(src, "es", {second: ES})
        merged, reviewed = reconcile(src, old, {"es": fresh})
        self.assertEqual(merged["localePairsPassingQa"], 2)
        self.assertEqual(merged["records"][0]["locales"]["es"]["translation"], ES)
        self.assertEqual(merged["records"][1]["locales"]["es"]["translation"], ES)
        self.assertFalse(merged["publicationAuthorized"])
        self.assertFalse(reviewed["publicationAuthorized"])
        self.assertEqual(reviewed["previousStructuralHoldsResolved"], 1)

    def test_valid_existing_translation_cannot_be_overwritten(self):
        src = sample()
        old = ledger(src, first_pass=True)
        first = src["records"][0]["observanceId"]
        equivalent = copy.deepcopy(ES)
        equivalent["origin"] += " En una nueva edición."
        fresh = packet(src, "es", {first: equivalent})
        merged, reviewed = reconcile(src, old, {"es": fresh})
        self.assertEqual(merged["records"][0]["locales"]["es"]["translation"], ES)
        self.assertEqual(reviewed["semanticPairsRepairedOrRecovered"], 0)

    def test_cross_language_or_wrong_source_witness_fails_closed(self):
        src = sample()
        old = ledger(src)
        first = src["records"][0]["observanceId"]
        polluted = copy.deepcopy(ES)
        polluted["origin"] = "La Organizzazione di origine è confermata dal documento."
        bad = packet(src, "es", {first: polluted})
        with self.assertRaisesRegex(ValueError, "FALSE_SEMANTIC_QA"):
            reconcile(src, old, {"es": bad})
        bad = packet(src, "es", {first: ES})
        bad["records"][0]["sourceSha256"] = "0"*64
        with self.assertRaisesRegex(ValueError, "CHANGED_SOURCE"):
            reconcile(src, old, {"es": bad})

    def test_structural_qa_years_must_match(self):
        src = sample()
        old = ledger(src)
        first = src["records"][0]["observanceId"]
        altered = copy.deepcopy(ES)
        altered["origin"] = altered["origin"].replace("2018", "2019")
        with self.assertRaisesRegex(ValueError, "FALSE_SEMANTIC_QA"):
            reconcile(src, old, {"es": packet(src, "es", {first: altered})})


if __name__ == "__main__":
    unittest.main()
