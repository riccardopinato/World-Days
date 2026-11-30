#!/usr/bin/env python3
"""Check that old drafts, research-only files and scope-excluded IDs never inflate coverage."""
import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tool"))
from report_current_world_days_coverage import coverage

EXCLUSIONS = [
    "ar-manuel-belgrano-remembrance",
    "se-gustavus-adolphus-day",
    "ph-w10-philippine-national-historical-commission-founding-anniversary",
    "ph-w13-made-in-the-philippines-product-week",
]
RUNTIME = {
    "mode": "WORLD_DAYS_CUMULATIVE_FASTTRACK_BULK_V1",
    "contentPackVersion": "2026.11.30.62",
    "newTotalIntegrated": 424,
    "contextualAfter": 4,
    "richEditorialAfter": 943,
}
SCOPE = {
    "mode": "WORLD_DAYS_CURATED428_FINAL_SCOPE_DECISIONS",
    "excludedCount": 4,
    "sourceDatasetsPreserved": True,
    "excludedFromUserVisibleCatalog": EXCLUSIONS,
}
MANIFEST = {"contentPackVersion": "2026.11.30.62"}


class CoverageTests(unittest.TestCase):
    def test_exact_main_424_and_four_excluded_not_pending(self):
        x = coverage(RUNTIME, SCOPE, MANIFEST)
        self.assertEqual(x["baseConsumerCatalogCount"], 947)
        self.assertEqual(x["catalogVisibleAfterScopeExclusion"], 943)
        self.assertEqual(x["integratedOriginSpecific"], 424)
        self.assertEqual(x["eligibleStillContextual"], 0)
        self.assertEqual(x["contextualIncludingExcluded"], 4)
        self.assertTrue(x["editorialQAIsNotHumanCertification"])
        self.assertFalse(x["storeReleased"])

    def test_prior_runtime_can_truthfully_have_unfinished_eligible_records(self):
        x = copy.deepcopy(RUNTIME)
        x.update(newTotalIntegrated=300, contextualAfter=128, richEditorialAfter=819)
        report = coverage(x, SCOPE, MANIFEST)
        self.assertEqual(report["eligibleStillContextual"], 124)

    def test_old_301_claim_against_current_pack_is_rejected(self):
        x = copy.deepcopy(RUNTIME)
        x["newTotalIntegrated"] = 301
        with self.assertRaises(ValueError):
            coverage(x, SCOPE, MANIFEST)

    def test_fake_scope_or_duplicate_exclusions_fail(self):
        x = copy.deepcopy(SCOPE)
        x["excludedFromUserVisibleCatalog"] = EXCLUSIONS[:3] + [EXCLUSIONS[0]]
        with self.assertRaises(ValueError):
            coverage(RUNTIME, x, MANIFEST)

    def test_mismatched_pack_and_fake_qa_fail(self):
        with self.assertRaises(ValueError):
            coverage(RUNTIME, SCOPE, {"contentPackVersion": "stale"})
        x = copy.deepcopy(RUNTIME)
        x["richEditorialAfter"] = 947
        with self.assertRaises(ValueError):
            coverage(x, SCOPE, MANIFEST)


if __name__ == "__main__":
    unittest.main(verbosity=2)
