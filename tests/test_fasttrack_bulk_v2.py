from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tool"))
import promote_curated_428_fasttrack_bulk_v1 as fast


class TestFastTrackBulkV2(unittest.TestCase):
    def test_exact_fixed_date(self):
        rules = [{"kind": "FIXED_DATE", "month": 12, "day": 11}]
        self.assertTrue(fast.canonical_date_matches("12-11", rules))
        self.assertFalse(fast.canonical_date_matches("12-12", rules))

    def test_first_monday_august(self):
        rules = [{"kind": "NTH_WEEKDAY", "month": 8, "weekday": 1, "occurrence": 1}]
        self.assertTrue(fast.canonical_date_matches("FIRST_MONDAY_AUGUST", rules))
        self.assertFalse(fast.canonical_date_matches("FIRST_TUESDAY_AUGUST", rules))

    def test_first_thursday_after_april_18(self):
        rules = [{"kind": "WEEKDAY_ON_OR_AFTER", "month": 4, "day": 19, "weekday": 4}]
        self.assertTrue(fast.canonical_date_matches("FIRST_THURSDAY_AFTER_APRIL_18", rules))
        self.assertFalse(fast.canonical_date_matches("FIRST_THURSDAY_AFTER_APRIL_19", rules))

    def test_last_weekday(self):
        rules = [{"kind": "LAST_WEEKDAY", "month": 5, "weekday": 1}]
        self.assertTrue(fast.canonical_date_matches("LAST_MONDAY_MAY", rules))

    def test_exact_month_range_matches_only_same_canonical_interval(self):
        rules = [{
            "kind": "FIXED_RANGE",
            "startMonth": 11, "startDay": 1,
            "endMonth": 11, "endDay": 30
        }]
        self.assertTrue(fast.canonical_date_matches("RANGE_11-01_11-30", rules))
        self.assertFalse(fast.canonical_date_matches("11-01", rules))
        self.assertFalse(fast.canonical_date_matches("RANGE_11-01_11-29", rules))
        self.assertFalse(fast.canonical_date_matches("RANGE_12-01_12-31", rules))

    def test_unknown_moving_date_never_promoted(self):
        self.assertFalse(fast.canonical_date_matches("MIDSUMMER?", [
            {"kind": "WEEKDAY_ON_OR_AFTER", "month": 6, "day": 20, "weekday": 6}]))
        self.assertFalse(fast.canonical_date_matches("04-19", [
            {"kind": "WEEKDAY_ON_OR_AFTER", "month": 4, "day": 19, "weekday": 4}]))

    def test_non_object_json_is_individual_hold(self):
        with tempfile.TemporaryDirectory() as d:
            old_root = fast.ROOT
            fast.ROOT = Path(d)
            try:
                payload = b"[]"
                (Path(d) / "array.json").write_bytes(payload)
                row = {"id": "bad-shape", "sourceFile": "array.json",
                       "sourceBlobSha": fast.blob_sha(payload)}
                records, holds = fast.inspect_sources_independently([row])
                self.assertEqual(records, {})
                self.assertEqual(list(holds), ["bad-shape"])
                self.assertEqual(holds["bad-shape"]["error"], "ValueError")
            finally:
                fast.ROOT = old_root

    def test_damaged_source_is_individual_hold(self):
        with tempfile.TemporaryDirectory() as d:
            old_root = fast.ROOT
            fast.ROOT = Path(d)
            try:
                valid = {"schemaVersion": 1, "id": "ok", "cohort": 2,
                         "narratives": {l: "original text " * 16 for l in fast.LANGS},
                         "status": "AI_DRAFT_SIX_LOCALE_SOURCE_CHECKED_NOT_RUNTIME_PUBLISHED"}
                path = Path(d) / "ok.json"
                payload = json.dumps(valid).encode()
                path.write_bytes(payload)
                items = [
                    {"id": "ok", "sourceFile": "ok.json", "sourceBlobSha": fast.blob_sha(payload)},
                    {"id": "broken", "sourceFile": "missing.json", "sourceBlobSha": "0"*40},
                ]
                rows, holds = fast.inspect_sources_independently(items)
                self.assertEqual(list(rows), ["ok"])
                self.assertEqual(list(holds), ["broken"])
                self.assertEqual(holds["broken"]["error"], "AssertionError")
            finally:
                fast.ROOT = old_root


if __name__ == "__main__":
    unittest.main()
