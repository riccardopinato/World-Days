"""Owner hold is a hard stop for GitHub Android release lanes, not source CI."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "release-kit" / "OWNER_RELEASE_HOLD.json"
SCRIPT = ROOT / "tool" / "validate_release_governance.py"


class OwnerReleaseHoldTests(unittest.TestCase):
    def test_owner_release_hold_is_explicit(self):
        data = json.loads(POLICY.read_text(encoding="utf-8"))
        self.assertEqual(data["schema_version"], 1)
        self.assertIs(data["owner_release_hold"], True)
        self.assertIs(data["release_authorized"], False)
        self.assertIn("production_signing", data["suspended_actions"])
        self.assertIn("signed_qa", data["suspended_actions"])
        self.assertIn("android_apk_build", data["suspended_actions"])

    def test_source_ci_stays_available_but_android_release_lanes_fail_closed(self):
        for workflow, expected_ok in (
            ("Development checks", True),
            ("Production Android Release", False),
            ("Signed Android QA", False),
            ("World Days — Gold 2027 visual + non-production ARM64 QA", False),
        ):
            with self.subTest(workflow=workflow):
                env = os.environ.copy()
                env["GITHUB_WORKFLOW"] = workflow
                run = subprocess.run(
                    [sys.executable, str(SCRIPT)],
                    cwd=ROOT, env=env, text=True,
                    capture_output=True, check=False,
                )
                self.assertEqual(run.returncode == 0, expected_ok)
                if not expected_ok:
                    self.assertIn("OWNER_RELEASE_HOLD", run.stdout + run.stderr)


if __name__ == "__main__":
    unittest.main()
