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

    def test_only_retired_ids_with_registered_source_proof_may_be_counted_as_retired(self):
        docs = list(fixture())
        docs[4]["records"].pop()
        with self.assertRaisesRegex(ValueError, "retired IDs missing registered source proof"):
            mod.inventory(*docs)

    @staticmethod
    def recovered_fixture():
        docs = list(fixture())
        docs[4]["contentPackVersion"] = "mock-2026.11.30"
        moved = docs[4]["records"].pop()
        ids = [moved["id"]] + [f"separate-recovered-{i:02d}" for i in range(31)]
        registry = {
            "mode": "WORLD_DAYS_OUTSIDE_ORIGINAL_ALLOWLIST_INDEPENDENT_SOURCE_RECOVERY_HOLD",
            "records": [
                {"id": oid,
                 "sourceFile": f"data/editorial/waves/curated_428_wave02_sources/fasttrack_bulk_{oid}.json",
                 "sourceBlobSha": "a" * 40, "canonicalCohort": 1,
                 "locales": ["en", "it", "es", "fr", "de", "pt"],
                 "runtimeIntegrated": False, "humanCertified": False}
                for oid in ids
            ],
        }
        receipt = {"contentPackVersion": "mock-2026.11.30",
                   "integratedIds": [moved["id"]], "integratedNew": 1}
        return docs, registry, receipt, moved["id"]

    def test_32_outside_source_ids_require_exact_runtime_receipt(self):
        docs, registry, runtime, recovered_id = self.recovered_fixture()
        report = mod.inventory(*docs, recovery=registry, runtime=runtime)
        self.assertEqual(report["recoveredOutsideQueueRetiredWithRuntimeReceipt"], 1)
        self.assertEqual(report["runtimeReceiptedOutsideQueueIds"], [recovered_id])
        self.assertEqual(report["canonicalPending"], 169)
        self.assertFalse(report["publicationAuthorized"])

    def test_outside_sources_cannot_fake_receipts_or_certification(self):
        docs, registry, runtime, recovered_id = self.recovered_fixture()
        with self.assertRaisesRegex(ValueError, "must be supplied together"):
            mod.inventory(*docs, recovery=registry)
        with self.assertRaisesRegex(ValueError, "outside-queue retirements missing runtime import receipt"):
            mod.inventory(*docs, recovery=registry,
                          runtime=dict(runtime, integratedIds=[], integratedNew=0))
        registry["records"][0]["humanCertified"] = True
        with self.assertRaisesRegex(ValueError, "cannot claim prior certification"):
            mod.inventory(*docs, recovery=registry, runtime=runtime)
        registry["records"][0]["humanCertified"] = False
        registry["records"][0]["sourceBlobSha"] = "unverified"
        with self.assertRaisesRegex(ValueError, "unverifiable outside-queue source provenance"):
            mod.inventory(*docs, recovery=registry, runtime=runtime)

    def test_outside_sources_must_match_exact_pack_and_avoid_duplicate_ids(self):
        docs, registry, runtime, recovered_id = self.recovered_fixture()
        with self.assertRaisesRegex(ValueError, "does not match the manifest"):
            mod.inventory(*docs, recovery=registry,
                          runtime=dict(runtime, contentPackVersion="stale-pack"))
        registry["records"][1]["id"] = registry["records"][0]["id"]
        with self.assertRaisesRegex(ValueError, "duplicate canonical IDs"):
            mod.inventory(*docs, recovery=registry, runtime=runtime)

    def test_excluded_scope_ids_remain_contextual_but_are_not_translation_work(self):
        docs, registry, runtime, _ = self.recovered_fixture()
        excluded = ["primary-00", "qwen-000"]
        scope = {
            "mode": "WORLD_DAYS_CURATED428_FINAL_SCOPE_DECISIONS",
            "excludedFromUserVisibleCatalog": excluded,
            "excludedCount": 2,
            "publicationAuthorizedByLedgerAlone": False,
            "records": [
                {"id": oid, "decision": "EXCLUDE_FROM_USER_VISIBLE_CATALOG"}
                for oid in excluded
            ],
        }
        report = mod.inventory(*docs, recovery=registry, runtime=runtime, scope=scope)
        self.assertEqual(report["canonicalPending"], 169)
        self.assertEqual(report["excludedScopePending"], 2)
        self.assertEqual(report["editorialEligiblePending"], 167)
        self.assertEqual(report["actionCounts"]["EXCLUDED_FROM_VISIBLE_CATALOG_NO_EDITORIAL_WORK"], 2)
        for row in report["records"]:
            if row["id"] in excluded:
                self.assertTrue(row["excludedFromVisibleCatalog"])
                self.assertEqual(row["action"], "EXCLUDED_FROM_VISIBLE_CATALOG_NO_EDITORIAL_WORK")
        scope["excludedCount"] = 1
        with self.assertRaisesRegex(ValueError, "inconsistent non-publication scope exclusion ledger"):
            mod.inventory(*docs, recovery=registry, runtime=runtime, scope=scope)

    def test_new_unknown_pending_id_fails_closed_even_if_manifest_lists_it(self):
        docs = list(fixture())
        docs[0]["records"][0]["id"] = "never-researched"
        docs[4]["records"].append({"id": "never-researched"})
        with self.assertRaisesRegex(ValueError, "missing pending"):
            mod.inventory(*docs)


if __name__ == "__main__":
    unittest.main()
