#!/usr/bin/env python3
"""Regression tests for the read-only Fast Track source-queue auditor."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "tool" / "audit_fasttrack_queue_sources.py"
spec = importlib.util.spec_from_file_location("fasttrack_queue_audit", SCRIPT)
audit_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit_module)


class QueueAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.waves = self.root / "data/editorial/waves"
        self.waves.mkdir(parents=True)
        self.sources = self.waves / "curated_428_wave01_sources"
        self.other_sources = self.waves / "curated_428_wave02_sources"
        self.sources.mkdir()
        self.other_sources.mkdir()
        for number, ids in enumerate((["one"], ["two"], ["three"]), 1):
            (self.waves / f"curated_428_unwritten_fasttrack_block_0{number}.json").write_text(
                json.dumps({"count": len(ids), "canonicalIds": ids}), encoding="utf-8"
            )
        self.patches = [
            patch.object(audit_module, "ROOT", self.root),
            patch.object(audit_module, "WAVES", self.waves),
            patch.object(audit_module, "SOURCE_DIRS", (self.sources, self.other_sources)),
        ]
        for item in self.patches:
            item.start()
            self.addCleanup(item.stop)

    def test_missing_sources_are_not_counted_as_approved(self):
        report = audit_module.audit()
        self.assertEqual(report["queueUnique"], 3)
        self.assertEqual(report["blocks"]["block02"]["sourceAbsent"], 1)
        self.assertIn("NOT QA", report["scope"])

    def test_source_presence_and_duplicate_file_are_reported(self):
        for name in ("first.json", "second.json"):
            (self.sources / name).write_text(json.dumps({"canonicalId": "two"}), encoding="utf-8")
        report = audit_module.audit()
        self.assertEqual(report["blocks"]["block02"]["sourcePresent"], 1)
        self.assertEqual(len(report["blocks"]["block02"]["duplicateSourceFiles"]["two"]), 2)

    def test_cross_block_overlap_fails_closed(self):
        path = self.waves / "curated_428_unwritten_fasttrack_block_03.json"
        path.write_text(json.dumps({"count": 1, "canonicalIds": ["two"]}), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            audit_module.audit()

    def test_invalid_count_fails_closed(self):
        path = self.waves / "curated_428_unwritten_fasttrack_block_02.json"
        path.write_text(json.dumps({"count": 2, "canonicalIds": ["two"]}), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Invalid count"):
            audit_module.audit()

    def test_malformed_source_is_visible_not_silently_counted(self):
        (self.sources / "broken.json").write_text("{", encoding="utf-8")
        report = audit_module.audit()
        self.assertEqual(len(report["malformedOrUnidentified"]), 1)
        self.assertEqual(report["blocks"]["block01"]["sourceAbsent"], 1)


if __name__ == "__main__":
    unittest.main()
