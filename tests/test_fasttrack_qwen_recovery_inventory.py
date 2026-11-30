#!/usr/bin/env python3
"""Prove the recovery census never loses, double counts or fabricates stories."""
import copy
import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "tool" / "fasttrack_qwen_recovery_inventory.py"
spec = importlib.util.spec_from_file_location("qwen_inventory", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def fixture():
    originals = [{"id": f"primary-{i:02d}", "sourceEvidence": [{"url": "https://gov.example.test"}]}
                 for i in range(36)]
    drafts = [{"id": f"qwen-{i:03d}", "status":
               "DRAFT_REQUIRES_INSTITUTIONAL_FACT_CHECK_AND_NATIVE_LANGUAGE"}
              for i in range(110)]
    drafts += [{"id": f"qwen-{i:03d}",
                "status": "HOLD_NO_RELEVANT_SECONDARY_LEADS"} for i in range(110, 137)]
    published = [{"id": f"qwen-{i:03d}"} for i in range(133, 137)]
    qa = [
        {"id": "qwen-000", "status": "QA_TRANSLATIONS_COMPLETE_HOLD_PRIMARY_SOURCES",
         "translations": {"en": "x", "it": "y", "es": "z", "fr": "a", "de": "b", "pt": "c"}},
        {"id": "qwen-001", "status": "HOLD_UNSUPPORTED_HISTORICAL_YEARS",
         "translations": {}},
        {"id": "qwen-135", "status": "QA_TRANSLATIONS_COMPLETE_HOLD_PRIMARY_SOURCES",
         "translations": {"en": "x", "it": "y", "es": "z", "fr": "a", "de": "b", "pt": "c"}},
    ]
    pending = originals + drafts[:-4]
    return ({"pendingCount": 169, "records": copy.deepcopy(pending)},
            {"records": copy.deepcopy(drafts)}, {"records": copy.deepcopy(qa)},
            {"records": copy.deepcopy(originals)}, {"records": copy.deepcopy(published)})


class RecoveryInventoryTests(unittest.TestCase):
    def test_all_169_ids_reconciled_in_two_nonoverlapping_lanes(self):
        actual = mod.inventory(*fixture())
        self.assertEqual(actual["canonicalPending"], 169)
        self.assertEqual(actual["historicalWorkIds"], 173)
        self.assertEqual(actual["sourceOriginalsAuthoredButUntranslated"], 36)
        self.assertEqual(actual["secondaryQwenCandidatesRemaining"], 133)
        self.assertEqual(actual["previouslyIntegratedSince173Queue"], 4)
        self.assertEqual(len(actual["records"]), 169)
        self.assertEqual(sum(actual["actionCounts"].values()), 169)
        self.assertEqual(actual["qaSixLocaleReadyButInstitutionalSourcesPending"], 1)
        self.assertFalse(actual["publicationAuthorized"])
        self.assertTrue(all(not r["integratedAlready"] for r in actual["records"]))

    def test_incomplete_canonical_queue_fails_closed(self):
        docs = list(fixture())
        docs[0] = {"pendingCount": 170, "records": docs[0]["records"]}
        with self.assertRaisesRegex(ValueError, "pendingCount"):
            mod.inventory(*docs)
        docs = list(fixture())
        docs[0]["records"].append({"id": "unknown-not-written"})
        docs[0]["pendingCount"] += 1
        with self.assertRaisesRegex(ValueError, "missing pending"):
            mod.inventory(*docs)

    def test_duplicate_source_ids_and_overlap_fails_closed(self):
        docs = list(fixture())
        docs[3]["records"][1] = docs[3]["records"][0]
        with self.assertRaisesRegex(ValueError, "duplicate"):
            mod.inventory(*docs)
        docs = list(fixture())
        docs[1]["records"][0]["id"] = docs[3]["records"][0]["id"]
        with self.assertRaisesRegex(ValueError, "overlapping"):
            mod.inventory(*docs)

    def test_manifest_entries_still_pending_are_holds_not_runtime_imports(self):
        docs = list(fixture())
        # Manifest includes a reviewed source that failed the runtime source gate.
        docs[4]["records"].append({"id": "primary-00"})
        actual = mod.inventory(*docs)
        self.assertEqual(actual["canonicalPending"], 169)
        self.assertEqual(actual["previouslyIntegratedSince173Queue"], 4)
        self.assertEqual(actual["manifestListedButStillPending"], 1)
        record = next(r for r in actual["records"] if r["id"] == "primary-00")
        self.assertTrue(record["listedInManifestButStillPending"])
        self.assertFalse(record["integratedAlready"])

    def test_only_retired_ids_with_manifest_proof_may_be_counted_as_published(self):
        docs = list(fixture())
        docs[4]["records"].pop()
        with self.assertRaisesRegex(ValueError, "retired IDs missing manifest proof"):
            mod.inventory(*docs)

    def test_new_unknown_pending_id_fails_closed_even_if_manifest_lists_it(self):
        docs = list(fixture())
        docs[0]["records"][0]["id"] = "never-researched"
        docs[4]["records"].append({"id": "never-researched"})
        with self.assertRaisesRegex(ValueError, "missing pending"):
            mod.inventory(*docs)


if __name__ == "__main__":
    unittest.main()
