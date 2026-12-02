"""Prevent loss of historical translations on reruns, held outputs or source drift."""
import copy
import subprocess
import sys
from pathlib import Path
import unittest

from tool.fasttrack_qwen_gold_history import QA, HOLD
from tool.merge_gold_history_review import monotonic_merge
from test_gold_history_qwen_contract import ES, sample


def ledger(source, first_pass=False, second_pass=False):
    items = []
    for i, row in enumerate(source["records"]):
        locales = {}
        if first_pass and i == 0:
            locales["es"] = {"status": QA, "translation": ES, "issues": []}
        if second_pass and i == 1:
            locales["es"] = {"status": QA, "translation": ES, "issues": []}
        items.append({
            "observanceId": row["observanceId"],
            "sourceSha256": row["researchInputSha256"],
            "sources": row["research"]["sourceUrls"],
            "locales": locales,
            "runtimePublished": False,
        })
    count = int(first_pass)+int(second_pass)
    return {
        "schemaVersion": 1, "mode": "GOLD_HISTORICAL_STORY_QWEN_100_REVIEW_ONLY",
        "sourceMainSha": "0f343468d99d5f37f8741d9ee839d82189922769",
        "sourceCatalogVersion": "2026.12.01.4", "eligibleSourceIds": 100,
        "localePairsPassingQa": count, "fourLocaleReadyIds": 0,
        "localePairsRemaining": 400-count,
        "publicationAuthorized": False, "runtimePublished": False,
        "humanCertified": False, "records": items,
    }


class MonotonicReviewTests(unittest.TestCase):
    def test_direct_script_entrypoint_resolves_tool_package(self):
        script = Path(__file__).resolve().parents[1] / "tool" / "merge_gold_history_review.py"
        result = subprocess.run(
            [sys.executable, str(script), "--help"],
            cwd=script.parents[1], capture_output=True, text=True, timeout=15
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--candidate", result.stdout)

    def test_interrupted_0_pair_rerun_cannot_erase_previous_passes(self):
        src = sample()
        old = ledger(src, first_pass=True)
        interrupted = ledger(src)
        result = monotonic_merge(src, old, interrupted)
        self.assertEqual(result["localePairsPassingQa"], 1)
        self.assertEqual(result["localePairsRemaining"], 399)
        self.assertEqual(result["records"][0]["locales"]["es"]["status"], QA)
        self.assertFalse(result["publicationAuthorized"])

    def test_independent_new_passes_are_added_without_rewriting_old(self):
        src = sample()
        old = ledger(src, first_pass=True)
        incoming = ledger(src, second_pass=True)
        result = monotonic_merge(src, old, incoming)
        self.assertEqual(result["localePairsPassingQa"], 2)
        self.assertEqual(result["records"][0]["locales"]["es"]["translation"], ES)
        self.assertEqual(result, monotonic_merge(src, result, incoming))

    def test_claimed_pass_with_year_drift_fails_closed(self):
        src = sample()
        old = ledger(src, first_pass=True)
        incoming = ledger(src, second_pass=True)
        incoming["records"][1]["locales"]["es"]["translation"] = copy.deepcopy(ES)
        incoming["records"][1]["locales"]["es"]["translation"]["origin"] = (
            ES["origin"].replace("2018", "2019")
        )
        with self.assertRaisesRegex(ValueError, "FORGED_QA"):
            monotonic_merge(src, old, incoming)

    def test_mutated_source_fingerprint_blocks_merge(self):
        src = sample()
        old, fresh = ledger(src, first_pass=True), ledger(src)
        fresh["records"][0]["sourceSha256"] = "0"*64
        with self.assertRaisesRegex(ValueError, "EVIDENCE_CHANGED"):
            monotonic_merge(src, old, fresh)


if __name__ == "__main__":
    unittest.main()
