# World Days — selective reconciliation of PR #153 and #228

Date: 2026-11-30
Repository baseline: `10f6a378a5951ab4234e0c64ea56402bc9fae79b` (main, before this PR)
Central App Factory baseline: `riccardopinato/App-Factory-Core@c7b08fa917565d5737f8273256557fc32d30ec7d`.

## Preservation and scope

- PR [#153](https://github.com/riccardopinato/World-Days/pull/153), source head `0a2444e487a5d42e8dbf9574c9df5ecf1cd3972b`: transferred exactly **8 source-backed facts** missing from the published six-locale legacy editorial source, affecting two observances and four target locales (es/fr/de/pt). EN/IT originals, identifiers, dates and provenance unchanged. Source references: [UNESCO](https://www.unesco.org/en/days/african-culture) and [UN Digital Library A/76/L.41/Add.1](https://digitallibrary.un.org/record/3965353). Added the structural fact-count parity gate, which is **not** a semantic certification.
- PR [#228](https://github.com/riccardopinato/World-Days/pull/228), source head `f7d996083ef42b30691a4248bc5debe879474b25`: transferred **15 unique original-source research records** absent from `main` to a **separate research-only supplement**. The sealed 36-original pilot stays untouched; the 15 unique IDs are preserved with anti-duplicate and canonical-cohort checks, **without importing the supplement into the active publisher or 173-item work-archive builder**. Each record retains its own source evidence, original language, date, and editorial review state.
- These 15 originals are **not** 15 new runtime publications and are **not automatically included in the live content work queue**; translations and per-ID source/domain review remain pending. The 428 cohort IDs are unchanged. Any record already published elsewhere remains retired from the pending archive through the existing post-import filter. Existing original IDs cannot be duplicated or counted as new publications by this salvage.
- No blind merge of either historical branch. No modification to `assets/data/editorial_*.json` in this PR. No changes to app identity, calendar rules, total observance catalog, or publishing thresholds.

## Research IDs preserved (source review still required)

- `tl-dfat-national-day` — Timor-Leste; date 05-20; original language `en`; source evidence maintained
- `tz-dfat-national-day` — Tanzania; date 04-26; original language `en`; source evidence maintained
- `ye-dfat-national-day` — Yemen; date 05-22; original language `en`; source evidence maintained
- `gh-dfat-national-day` — Ghana; date 03-06; original language `en`; source evidence maintained
- `na-dfat-national-day` — Namibia; date 03-21; original language `en`; source evidence maintained
- `zw-dfat-national-day` — Zimbabwe; date 04-18; original language `en`; source evidence maintained
- `rw-dfat-national-day` — Rwanda; date 07-01; original language `en`; source evidence maintained
- `zm-dfat-national-day` — Zambia; date 10-24; original language `en`; source evidence maintained
- `bw-dfat-national-day` — Botswana; date 09-30; original language `en`; source evidence maintained
- `gn-dfat-national-day` — Guinea; date 10-02; original language `fr`; source evidence maintained
- `gw-dfat-national-day` — Guinea-Bissau; date 09-24; original language `en`; source evidence maintained
- `ss-dfat-national-day` — South Sudan; date 07-09; original language `en`; source evidence maintained
- `to-dfat-national-day` — Tonga; date 06-04; original language `en`; source evidence maintained
- `lr-dfat-national-day` — Liberia; date 07-26; original language `en`; source evidence maintained
- `sc-dfat-national-day` — Seychelles; date 06-29; original language `en`; source evidence maintained

## Acceptance gates

1. Published source is three unique observances, six locales each, exact fact-count parity for each observance; precisely eight restored facts without changes to EN/IT.
2. Research files preserve 51 unique originals in total (sealed 36 unchanged + 15 separate archival HOLDs); no translations or flags falsely indicate publication or certification.
3. GitHub Development checks, including `tool/publish_pr119_recovered_three.py`, the sealed 36-original Qwen tests, the separate PR228 preservation test, and the unchanged `tool/build_fasttrack_editorial_archive.py`, must pass on the final PR SHA.
4. Check generated runtime import report for HOLDs and actual counts; CI success alone does not certify publication or all historical source-target pairs.
5. Retire original PRs **only after** this reconciliation is merged and their branch diffs are accounted for. Preserve links to both source PRs.
