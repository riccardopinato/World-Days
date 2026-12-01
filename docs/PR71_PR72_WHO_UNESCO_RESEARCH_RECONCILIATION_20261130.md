# World Days — selective source-research recovery: historical PR #71 and #72

Date: 2026-11-30. Originating branches are based on obsolete `content/fast02-civic-20261110`, not directly mergeable onto current `main`.

## What is preserved

- [PR #71](https://github.com/riccardopinato/World-Days/pull/71), head `cf4e48823b4af8ad6b7133f4dc9b56326caae627`: `WHO_PRIMARY_FIVE_SOURCE_AUDIT_20261110.json`, exact original Git blob `ad40ae68f444709f0fa041562c73af3db720f26e`, five source-index research records.
- [PR #72](https://github.com/riccardopinato/World-Days/pull/72), head `45aba71d0d76605960ac90fde2bee2e3cbfad238`: `UNESCO_PRIMARY_SOURCE_AUDIT_20261110.json`, exact original Git blob `e1acf4f0262fbc309eaab90dd84a475609ac65c9`, two source-index research records.

Both JSON documents remain **research-only** with `SOURCE_DATE_AUTHENTICATED_NOT_MERGED` per item and explicit `notCertified` fields for human review, UN designation, historical introduction and product merge. Dates are source-as-indexed values, not publication approvals or seven newly published observances.

## Consolidated checks

`tool/validate_pr71_pr72_source_recovery.py` combines the two source-only gates without overwriting the mutually divergent historical `tool/validate_primary_institution_lane.py` versions. It checks row count, institution URL hostname, source/status flags and date-rule interpretation for 2026–2028. The first-Thursday UNESCO campaign and last-Sunday WHO campaign are covered by explicit regression tests. This is a **structural audit**, not an external re-verification of page content or a semantic certificate.

Tests fail closed on invented publication status, fake institutional hostnames, duplicate names, and unsupported recurrence. CI invokes the combined script and its unit tests.

## Exclusions

- No changes to canonical registry, existing 1111 discovery dataset, 428 editorial cohort or six-locale published stories.
- No new global/national records, date changes or automatic import into World Days.
- No assertion that WHO campaigns were all instituted by WHA, or UNESCO observances by UNGA.
- Do not wholesale-merge legacy #71/#72 workflow paths or their obsolete base branch.
- Source research may only be promoted after deduplication against the **current** catalogue and originator/date/locale checks.

After verified merge of this selective replacement, close the two old PRs as superseded with original provenance preserved. #73/#74 remain separate dependent proposals.
