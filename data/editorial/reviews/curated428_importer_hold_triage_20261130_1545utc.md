# Curated 428 — exact-head importer triage (2026-11-30 15:45 UTC)

Evidence: Development checks run https://github.com/riccardopinato/World-Days/actions/runs/46453875662, head `8b4e869b5b4357fc76db288cb0ee399a59afdaa5`. CI conclusion SUCCESS is not equivalent to all records imported.

`FASTTRACK_BULK_INTEGRATION_RESULT`: candidates=193, integrated=188, hold=5, total=410, pack=2026.11.30.54. Cohort contextual pending=18; main baseline must be checked separately. Do not merge while unresolved. The 5 HOLD records must not be counted as integrated:

| ID | Gate outcome | Required correction |
| --- | --- | --- |
| ee-sovereignty-declaration-day | HOLD_SOURCE_INTEGRITY / AssertionError | Compare pinned source blob with manifest and importer expectations; restore immutable SHA provenance before retry |
| fi-evacuees-day-in-finland | HOLD_SOURCE_OR_STRUCTURAL_QA / PLACEHOLDER_ES, PLACEHOLDER_PT | Replace actual Spanish and Portuguese placeholders with source-faithful original translations; recheck six-locale parity |
| fi-tove-jansson-and-finnish-art-day | HOLD_SOURCE_OR_STRUCTURAL_QA / PLACEHOLDER_ES | Replace Spanish placeholder, preserving exact civic observance scope; recheck source evidence and all locales |
| tl-dfat-national-day | HOLD_SOURCE_OR_STRUCTURAL_QA / SOURCE_TOO_GENERIC | Obtain specific primary institutional source; maintain research-only admission until independently authorized source recovery gate passes |
| tr-dfat-national-day | HOLD_SOURCE_OR_STRUCTURAL_QA / SOURCE_TOO_GENERIC | Obtain specific primary institutional source documenting 29 October and constitutional proclamation, not a generic country page |

Runtime pending IDs (18): ar-manuel-belgrano-remembrance; cu-dfat-national-day; ee-sovereignty-declaration-day; fi-evacuees-day-in-finland; fi-tove-jansson-and-finnish-art-day; gn-dfat-national-day; om-dfat-national-day; ph-w10-philippine-department-of-education-founding-anniversary; ph-w10-philippine-national-historical-commission-founding-anniversary; ph-w13-made-in-the-philippines-product-week; ph-w13-national-punctuality-and-civility-consciousness-month; ph-w13-volunteerism-month-philippines; rw-dfat-national-day; sc-dfat-national-day; se-gustavus-adolphus-day; th-dfat-national-day; tl-dfat-national-day; tr-dfat-national-day.

Decision: preserve all HOLD fail-closed; do not extend immutable 281 source allowlist, change canonical dates, promote research drafts or merge. This is a QA triage checkpoint, **not** an editorial source import or approval. Next edit must address individual source files with exact blob SHA and run exact-head QA.