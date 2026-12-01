#!/usr/bin/env python3
"""Regression tests for the Fast Track 4 fail-closed differential classifier."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tool"))
import fasttrack4_delta as ft

FOLDER = "data/editorial/waves/curated_428_wave02_sources"
PATH = FOLDER + "/fasttrack_bulk_test-day.json"


class DeltaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.patched = patch.object(ft, "ROOT", self.root)
        self.patched.start()
        self.addCleanup(self.patched.stop)
        self.run_git("init", "-q")
        self.run_git("config", "user.email", "ci@example.invalid")
        self.run_git("config", "user.name", "Fast Track Test")
        self.item = {
            "schemaVersion": 1,
            "id": "test-day",
            "status": "AI_DRAFT_SIX_LOCALE_SOURCE_CHECKED_NOT_RUNTIME_PUBLISHED",
            "review": "PENDING",
            "date": "01-01",
            "country": "IT",
            "sourceEvidence": [{"url": "https://example.org/source",
                                "claim": "Dated observance verified"}],
            "narratives": {lang: ("A factual narrative for the day in " + lang + " ") * 4
                           for lang in ft.LANGS},
            "runtimeRichEditorialApproved": False,
        }
        self.write_item()
        self.commit()
        self.base = self.rev()

    def run_git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, stderr=subprocess.PIPE).decode().strip()

    def write_item(self, path=PATH):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(self.item, ensure_ascii=False), encoding="utf-8")

    def commit(self):
        self.run_git("add", "-A")
        self.run_git("commit", "-qm", "test fixture")

    def rev(self):
        return self.run_git("rev-parse", "HEAD")

    def result(self):
        return ft.inspect(self.base, self.rev())

    def test_one_locale_delta_reuses_five_unchanged_fingerprints(self):
        self.item["narratives"]["it"] += " Aggiornamento verificato."
        self.write_item()
        self.commit()
        r = self.result()
        self.assertEqual(r["mode"], "FAST")
        self.assertEqual(r["changedIds"], ["test-day"])
        self.assertEqual(r["changedLocales"], [{"id": "test-day", "locale": "it"}])
        self.assertEqual(r["unchangedLocaleFingerprints"], 5)
        self.assertFalse(r["reusedEditorialApprovals"])
        self.assertFalse(r["runtimePublished"])
        self.assertEqual(len(r["sha256ByIdLocale"]["test-day"]), 6)

    def test_source_evidence_change_forces_full(self):
        self.item["sourceEvidence"][0]["claim"] += " revised"
        self.write_item()
        self.commit()
        self.assertEqual(self.result()["mode"], "FULL")

    def test_canonical_identity_change_forces_full(self):
        self.item["id"] = "different-day"
        self.write_item()
        self.commit()
        self.assertEqual(self.result()["mode"], "FULL")

    def test_missing_locale_blocks(self):
        del self.item["narratives"]["pt"]
        self.write_item()
        self.commit()
        self.assertEqual(self.result()["mode"], "BLOCKED")

    def test_approval_flip_blocks(self):
        self.item["runtimeRichEditorialApproved"] = True
        self.write_item()
        self.commit()
        self.assertEqual(self.result()["mode"], "BLOCKED")

    def test_deletion_forces_full(self):
        (self.root / PATH).unlink()
        self.commit()
        self.assertEqual(self.result()["mode"], "FULL")

    def test_unknown_code_change_forces_full(self):
        target = self.root / "tool" / "new.py"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("print('new')\n")
        self.commit()
        self.assertEqual(self.result()["mode"], "FULL")

    def test_new_research_source_is_fast_but_not_approved(self):
        self.item["id"] = "another-day"
        self.write_item(FOLDER + "/another.json")
        self.commit()
        r = self.result()
        self.assertEqual(r["mode"], "FAST")
        self.assertEqual(len(r["changedLocales"]), 6)

    def test_duplicate_ids_across_added_sources_block(self):
        self.item["id"] = "duplicated-day"
        self.write_item(FOLDER + "/new-a.json")
        self.write_item(FOLDER + "/new-b.json")
        self.commit()
        self.assertEqual(self.result()["mode"], "BLOCKED")

    def test_no_diff_not_fast(self):
        self.assertEqual(self.result()["mode"], "FULL")

    def test_unavailable_ref_not_fast(self):
        self.assertEqual(ft.inspect("bad-ref", self.rev())["mode"], "FULL")


if __name__ == "__main__":
    unittest.main()
