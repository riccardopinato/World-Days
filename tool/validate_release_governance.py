#!/usr/bin/env python3
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Every named Android artifact-producing lane must respect the owner HOLD.
# Non-production Gold QA also builds an APK, which the hold explicitly suspends.
# Only owner authorization plus a reviewed PR may change release status.
_RELEASE_LANES = frozenset({
    "Production Android Release",
    "Signed Android QA",
    "World Days — Gold 2027 visual + non-production ARM64 QA",
})
if os.getenv("GITHUB_WORKFLOW") in _RELEASE_LANES:
    hold_path = ROOT / "release-kit" / "OWNER_RELEASE_HOLD.json"
    try:
        hold = json.loads(hold_path.read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError, OSError):
        raise SystemExit("OWNER_RELEASE_HOLD: release policy missing/invalid; no Android signing")
    if (hold.get("schema_version") != 1
            or hold.get("owner_release_hold") is not False
            or hold.get("release_authorized") is not True):
        raise SystemExit(
            "OWNER_RELEASE_HOLD: APK/signing/physical Play work suspended "
            "by owner; stop before Android signing or AAB build"
        )
PUBSPEC = ROOT / "pubspec.yaml"
PRODUCTION_WORKFLOW = ROOT / ".github" / "workflows" / "android-production-release.yml"
SIGNED_QA_WORKFLOW = ROOT / ".github" / "workflows" / "android-signed-qa.yml"

pubspec = PUBSPEC.read_text(encoding="utf-8")
workflow = PRODUCTION_WORKFLOW.read_text(encoding="utf-8")
signed_qa_workflow = SIGNED_QA_WORKFLOW.read_text(encoding="utf-8")

match = re.search(
    r"^version:\s*([0-9]+\.[0-9]+\.[0-9]+)\+([1-9][0-9]*)\s*$",
    pubspec,
    flags=re.MULTILINE,
)
assert match, "pubspec version must be MAJOR.MINOR.PATCH+positiveBuildNumber"

version_name, version_code = match.groups()
assert int(version_code) >= 4, "versionCode must not regress below the post-0.3 production floor"

assert 'refs/heads/main' in workflow, "production workflow must require main"
assert 'python3 tool/verify_main_ruleset.py' in workflow, (
    "production workflow must fail closed on missing main ruleset"
)
assert 'WORLD_DAYS_VERSION_NAME' in workflow
assert 'WORLD_DAYS_VERSION_CODE' in workflow
assert '--build-name "$WORLD_DAYS_VERSION_NAME"' in workflow
assert '--build-number "$WORLD_DAYS_VERSION_CODE"' in workflow
assert '--build-number "$GITHUB_RUN_NUMBER"' not in workflow
assert 'versionName=%s' in workflow
assert 'versionCode=%s' in workflow
assert 'write_android_artifact_manifest.py' in workflow
assert 'production-artifact-manifest.json' in workflow

assert 'WORLD_DAYS_VERSION_NAME' in signed_qa_workflow
assert 'WORLD_DAYS_VERSION_CODE' in signed_qa_workflow
assert '--build-name "$WORLD_DAYS_VERSION_NAME"' in signed_qa_workflow
assert '--build-number "$WORLD_DAYS_VERSION_CODE"' in signed_qa_workflow
assert '--build-number "$GITHUB_RUN_NUMBER"' not in signed_qa_workflow
assert 'write_android_artifact_manifest.py' in signed_qa_workflow
assert 'signed-qa-artifact-manifest.json' in signed_qa_workflow

print(
    f"release governance ok: versionName={version_name} "
    f"versionCode={version_code} productionSource=main"
)
