# Release Kit v1 — World Days

**Candidate only · NOT STORE READY · zero verified PASS.**

Factory baseline: `riccardopinato/App-Factory-Core@24971bfc4913d4d9be399c138185fb089e30c970` (Golden Index v32). This repo declaration is based on source `06ea8b3eb680cf6d267ec4ac031d1691bcb66432`, not a validated production build.

## Project-specific source inputs
- `AGENTS.md`
- `docs/PRODUCT_BIBLE.txt`
- `docs/DATA_SAFETY_INPUTS.md`
- `docs/RELEASE_GOVERNANCE.md`

## Scope and evidence boundary
AdMob/UMP and Google Play Billing are present in pubspec but not independently verified in a distributed app. Notification permission must be reviewed on the merged Android manifest. Owner's hold on Android APK distribution, physical certification, signing, billing and Play publication remains active: this manifest does not authorize or resume those operations.

The 14 gate states are provisional declarations, not certification. A conditional NOT_APPLICABLE requires source/SDK/merged-manifest confirmation for the exact release. All ten common gates remain NOT_VERIFIED. Links are null rather than fabricated URLs. Repository-relative documents are evidence pointers, not legal/Store attestation. No user data, app implementation, build, signing, distribution or Play settings were changed.

Validate with the canonical Factory Core script: `python3 /path/to/App-Factory-Core/release-kit/v1/check_manifest.py release-kit/manifest.json`. Expected: structural validity and NOT READY. Before Store promotion recheck merged permissions/SDKs, public privacy/support/deletion destinations, physical behavior, exact signed artifact, Data Safety and Play Console.

## Owner HOLD enforced before release artifact (09/12/2026)

`release-kit/OWNER_RELEASE_HOLD.json` retains `owner_release_hold=true` / `release_authorized=false`. Both existing Android release workflows invoke `tool/validate_release_governance.py` before signing/build; in their GitHub workflow context the validator stops with `OWNER_RELEASE_HOLD`. Normal Flutter source CI/Web Preview remains usable. The Android signed-QA workflow YAML was **not modified** to avoid its self-triggering push rule. Only explicit owner authorization and a separately reviewed PR can lift the restriction.
