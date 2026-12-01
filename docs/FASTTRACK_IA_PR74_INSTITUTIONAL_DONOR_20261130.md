# World Days — Fast Track IA institutional bulk donor (PR #74)

**Date:** 2026-11-30. **Target baseline:** `main@8cc1ad42fcad111b69df1bb6a8e332ea990700e3`. **Factory Core baseline:** `App-Factory-Core@c7b08fa917565d5737f8273256557fc32d30ec7d` (current pinned baseline for this reconciliation).

## Provenance and applicability

This work selectively adapts `tool/bulk_intake.py` from historical [PR #74](https://github.com/riccardopinato/World-Days/pull/74), head `3a232e6b2321f9a9032a8019847324db6544a801`, Git blob `d7a881526486779e26ed99b1728a606c3814cf9e`, and its synthetic test suite/blob `1859c23997439cfbf1eec1cbe9f810aafe76f79f`. The historical #74 is based on unpublished/obsolete proposal #73 and previous Wave09, which assumed a **456-item catalog baseline** and 511 eventual items. Current World Days has a separate 1111-plus discovery catalog and 428 editorial cohort. **Do not import that count contract, old build_dataset.py, bulk_approved.py or obsolete dependent workflow** into current main.

## Donor capabilities accepted

- Source-first intake batches of **0 to 50 independent candidates**; batches may be preprocessed in parallel by Fast Track IA without forcing serial researcher work.
- Canonical ID/title/alias duplicate screening against the *current generated* `official_core.json` plus in-batch collisions (including future rows). Unicode-safe normalized keys protect accented aliases.
- Source evidence registered per individual item: original document `originId` groups reposts of the same original; five mirrored URLs do **not** constitute five independent confirmations. A contradictory source calendar date blocks that candidate.
- Automatic date-vector checks for 2026, 2027 and 2028: `FIXED_DATE`, `NTH_WEEKDAY` and `LAST_WEEKDAY`; fifth-weekday absence and invalid weekdays fail closed.
- Six display title locales `en/it/es/fr/de/pt`, country scope/market code, institution/authority class, identity/date evidence links and source review gaps; one per-record report with explicit blockers.

## Essential safety adaptations

The donor's `--emit-approved` and `bulk_approved.py` are **not ported**. A JSON field `editorialApproval.status=QUALIFIED_APPROVED` is an unverified claim when authored by AI or a researcher; it must never be treated as independent human signoff. Likewise, a user-supplied HTTPS URL, source excerpt, issuer classification or `sourceReviewedOn` cannot prove an institution's page was checked by an independent auditor: this tool does **not** access the Internet or authenticate claims. Source host allowlisting is only a conservative structural check; new legitimate institutional hosts will be blocked pending explicit review rather than silently trusted.

The new `tool/fasttrack_institutional_intake.py` returns **`RESEARCH_REVIEWABLE`** or **`BLOCKED`** for each record, with global `publicationAuthorized:false`, `humanCertified:false` and `runtimeChanged:false`. No `ELIGIBLE_TO_PUBLISH` or automated approved catalog file is produced. It does not import candidate histories, alter runtime editorial status or mark six-locale stories as fact-checked.

Research readiness does **not** equal historical truth or official designation; exclusion of birth/death anniversaries, semantic identity, legal/calendar continuity and six-language historical narrative correctness remain separate Fast Track IA / editorial gates. **No proprietary/cloud AI API is required** by the donor validator.

## How to run

After `python3 tool/build_dataset.py` has generated the current catalog (as done by existing Development checks):

```bash
python3 tool/fasttrack_institutional_intake.py \\
  --input data/intake/fasttrack_institutional_research_template.json \\
  --report build/fasttrack_institutional_research_report.json
```

Populate a copy of the input template with up to 50 candidate records. The output is a research **review report only**, not a publishing artefact. Keep source evidence and all six titles in the source batch until separate review. For 100–500 candidates, use multiple 50-row independent files, optionally processed concurrently, then consolidate keyed by canonical ID with conflict review; do not aggregate those into a single unsupported publication action.

## Acceptance / non-goals

- Tests: inherited donor 50-row, mirror-origin, date conflict, source absence, title/alias and country constraints, plus Unicode collisions, invented approval, malformed weekday and over-50 rejection.
- Exact-head GitHub Development checks, including current generated catalog and Flutter/Web tests, before merge; then post-merge CI.
- No changes to published six-locale runtime content, number of visible days, identity, release pipeline, signed APK, existing Qwen translations or the four excluded-scope IDs.
- No legacy PR #74 merge: keep it open as a broader, blocked proposal unless its remaining source-contract/auto-publish parts have been explicitly reconciled or formally retired.
- **Future donor phase:** a separate, source-pinned, independently reviewed adapter may promote only individually approved and checked dossiers through the existing canonical publication workflow. No automatic trust escalation from source-readiness to editorial approval.
