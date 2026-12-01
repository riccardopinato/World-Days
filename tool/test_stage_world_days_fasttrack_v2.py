import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parent))
from fasttrack_v2_engine import run, validate_output
from stage_world_days_fasttrack_v2 import stage_existing

LOCALES = ("en", "it", "es", "fr", "de", "pt")


class WorldDaysFastTrackV2Test(unittest.TestCase):
    def test_existing_authored_manifest_stages_in_bounded_parallel_workers(self):
        first, cache, staged = stage_existing(limit=100, batch_size=25, workers=4)
        self.assertEqual(first["hold"], 0)
        self.assertEqual(first["canonicalInputWindow"], len(staged))
        self.assertEqual(first["stagedPreviouslyAuthored"], len(staged))
        self.assertEqual(first["authoredOrTranslatedByThisWorker"], 0)
        self.assertEqual(first["appIntegrated"], 0)
        self.assertEqual(first["humanCertified"], False)
        self.assertGreaterEqual(first["workerCalls"], 2)
        for rec in staged:
            self.assertEqual(set(rec["locales"]), set(LOCALES))
            self.assertTrue(rec["previouslyAuthored"])
            self.assertTrue(rec["sourceEvidence"])
        again, second_cache, second_staged = stage_existing(
            limit=100, cache=cache, batch_size=25, workers=4,
        )
        self.assertEqual(again["workerCalls"], 0)
        self.assertEqual(again["cacheHits"], len(staged))
        self.assertEqual(second_cache, cache)
        self.assertEqual(second_staged, staged)

    def test_500_logical_window_with_small_25_record_worker_batches(self):
        # Uses real already authored source records; does not create new stories.
        report, _, rows = stage_existing(limit=150, batch_size=25, workers=8)
        self.assertEqual(report["canonicalInputWindow"], 150)
        self.assertEqual(report["stagedPreviouslyAuthored"], len(rows))
        self.assertEqual(report["workerCalls"], 6)
        self.assertEqual(report["authoredOrTranslatedByThisWorker"], 0)
        self.assertEqual(report["appIntegrated"], 0)

    def test_source_only_worker_cannot_claim_publication_or_certification(self):
        with self.assertRaises(ValueError):
            validate_output({
                "id": "test", "humanCertified": True,
                "locales": {lang: (lang + " ") * 60 for lang in LOCALES},
            }, "test", list(LOCALES))

    def test_source_window_is_bounded(self):
        with self.assertRaises(ValueError):
            stage_existing(limit=1001)
        with self.assertRaises(ValueError):
            stage_existing(offset=-1)


if __name__ == "__main__":
    unittest.main()
