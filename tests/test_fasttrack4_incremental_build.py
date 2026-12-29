#!/usr/bin/env python3
"""Fast Track 4 incremental snapshot unit tests; standard library only."""
import io
import json
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tool"))
import fasttrack4_incremental_build as ft


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.root_patch = patch.object(ft, "ROOT", self.root)
        self.root_patch.start()
        self.addCleanup(self.root_patch.stop)
        self.script = self.root / "tool/fasttrack3_build_all.sh"
        self.script.parent.mkdir(parents=True)
        self.script.write_text(
            '#!/bin/bash\nset -euo pipefail\ncd "$(dirname "$0")/.."\n'
            'python3 tool/market_wave04.py\n'
            'python3 tool/build_dataset.py\n' + ft.MARKER + '\n'
            'python3 tool/publish_admitted_institutional_delta.py\n',
            encoding="utf-8")
        self.script_patch = patch.object(ft, "SCRIPT", self.script)
        self.script_patch.start()
        self.addCleanup(self.script_patch.stop)
        self.git("init", "-q")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "FastTrack4")
        input_file = self.root / "data/sample.json"
        input_file.parent.mkdir()
        input_file.write_text('{"source":true}\n', encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "test repo")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, stderr=subprocess.PIPE)

    def jsonfile(self, relative, obj):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(obj), encoding="utf-8")

    def generated_fixture(self):
        ids = ["day-%04d" % i for i in range(947)]
        self.jsonfile("assets/data/official_core.json",
                      {"records": [{"id": x} for x in ids]})
        # Deliberately use a different order than official_core: parity matters
        # across six locales, not identical catalog/editorial display order.
        ids.reverse()
        for lang in ft.LANGS:
            self.jsonfile("assets/data/editorial_" + lang + ".json",
                          {"entries": [{"observanceId": x, "text": lang} for x in ids]})
        self.jsonfile("assets/data/occurrences_2026.json",
                      {"dateIndex": [None] * 365})
        self.jsonfile("reports/stage/ledger.json", {"ok": True})
        self.jsonfile("build/tranche.json", {"checkpoint": 947})

    def test_exact_shell_split_keeps_preamble(self):
        before, after = ft.scripts()
        self.assertIn("python3 tool/build_dataset.py", before)
        self.assertNotIn("python3 tool/publish_admitted_institutional_delta.py", before)
        self.assertIn("python3 tool/publish_admitted_institutional_delta.py", after)
        self.assertTrue(after.startswith("#!/bin/bash\nset -euo pipefail\n"))

    def test_input_fingerprint_changes_with_source_not_readme(self):
        first = ft.input_fingerprint(self.root)
        (self.root / "README.md").write_text("notes", encoding="utf-8")
        self.git("add", "README.md")
        self.git("commit", "-qm", "docs")
        self.assertEqual(first, ft.input_fingerprint(self.root))
        (self.root / "data/sample.json").write_text('{"source":false}\n')
        self.assertNotEqual(first, ft.input_fingerprint(self.root))

    def test_cache_restore_warm_and_unchanged(self):
        self.generated_fixture()
        fp = ft.input_fingerprint(self.root)
        ft.save_cache(fp, self.root)
        self.assertTrue((self.root / "build/fasttrack4_legacy947.tar.gz").exists())
        (self.root / "assets/data/official_core.json").unlink()
        (self.root / "reports/stage/ledger.json").unlink()
        self.assertTrue(ft.restore_cache(fp, self.root))
        ft.validate_legacy(self.root)
        self.assertTrue((self.root / "reports/stage/ledger.json").exists())

    def test_changed_fingerprint_rejects_snapshot(self):
        self.generated_fixture()
        fp = ft.input_fingerprint(self.root)
        ft.save_cache(fp, self.root)
        self.assertFalse(ft.restore_cache("0" * 64, self.root))

    def test_corrupt_bytes_fail_closed(self):
        self.generated_fixture()
        fp = ft.input_fingerprint(self.root)
        ft.save_cache(fp, self.root)
        dest = self.root / "build/fasttrack4_legacy947.tar.gz"
        dest.write_bytes(b"not-a-tar-archive")
        self.assertFalse(ft.restore_cache(fp, self.root))

    def test_source_bundle_with_extra_member_rejected(self):
        self.generated_fixture()
        fp = ft.input_fingerprint(self.root)
        ft.save_cache(fp, self.root)
        dest = self.root / "build/fasttrack4_legacy947.tar.gz"
        extra = self.root / "build/fasttrack4_repacked.tar.gz"
        with tarfile.open(dest, "r:gz") as src:
            with tarfile.open(extra, "w:gz") as out:
                for m in src.getmembers():
                    out.addfile(m, src.extractfile(m))
                raw = b"unexpected"
                info = tarfile.TarInfo("../outside.txt")
                info.size = len(raw)
                out.addfile(info, io.BytesIO(raw))
        extra.replace(dest)
        self.assertFalse(ft.restore_cache(fp, self.root))
        self.assertFalse((self.root.parent / "outside.txt").exists())

    def test_locale_corruption_invalidates_legacy(self):
        self.generated_fixture()
        self.jsonfile("assets/data/editorial_it.json", {"entries": []})
        with self.assertRaises(ValueError):
            ft.validate_legacy(self.root)

    def test_cache_snapshot_contains_only_json_allowlist(self):
        self.generated_fixture()
        (self.root / "reports/stage/untrusted.bin").write_bytes(b"binary")
        (self.root / "build/fasttrack4_legacy_build.sh").write_text("script")
        fp = ft.input_fingerprint(self.root)
        ft.save_cache(fp, self.root)
        with tarfile.open(self.root / "build/fasttrack4_legacy947.tar.gz", "r:gz") as archive:
            members = [x.name for x in archive.getmembers()]
        self.assertNotIn("reports/stage/untrusted.bin", members)
        self.assertNotIn("build/fasttrack4_legacy_build.sh", members)

    def test_changed_locale_order_invalidates_legacy(self):
        self.generated_fixture()
        loc = self.root / "assets/data/editorial_it.json"
        payload = json.loads(loc.read_text())
        payload["entries"].reverse()
        self.jsonfile("assets/data/editorial_it.json", payload)
        with self.assertRaises(ValueError):
            ft.validate_legacy(self.root)


    def test_only_additive_admission_source_preserves_legacy_cache_key(self):
        path = self.root / "data/intake/fasttrack3_primary_global41_20261201.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('{"revision":1}', encoding="utf-8")
        self.git("add", "data/intake/fasttrack3_primary_global41_20261201.json")
        self.git("commit", "-qm", "add additive only input")
        legacy = ft.input_fingerprint(self.root, phase="legacy")
        entire = ft.input_fingerprint(self.root, phase="full")
        path.write_text('{"revision":2}', encoding="utf-8")
        self.assertEqual(legacy, ft.input_fingerprint(self.root, phase="legacy"))
        self.assertNotEqual(entire, ft.input_fingerprint(self.root, phase="full"))
        other = self.root / "data/sample.json"
        other.write_text('{"revision":"legacy changed"}', encoding="utf-8")
        self.assertNotEqual(legacy, ft.input_fingerprint(self.root, phase="legacy"))

    def test_unknown_fingerprint_phase_fails_closed(self):
        with self.assertRaises(ValueError):
            ft.input_fingerprint(self.root, phase="other")



if __name__ == "__main__":
    unittest.main()
