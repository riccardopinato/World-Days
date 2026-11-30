# World Days — Qwen source-retirement reconciliation (30 November 2026)

## Authoritative post-import state

Source: completed `Development checks` on `main@b9ca5ed4e4c6ea21f54d7f5f72d7394e99073d1a`, run `46524976363`, `world-days-fasttrack-173-editorial-work-archive` artifact (downloaded from GitHub Actions).

The current six-locale contextual queue has **4 IDs** (the historical 173 queue is not an immutable target):
- `ar-manuel-belgrano-remembrance`
- `ph-w10-philippine-national-historical-commission-founding-anniversary`
- `ph-w13-made-in-the-philippines-product-week`
- `se-gustavus-adolphus-day`

Every one is `QUEUED_FOR_RESEARCH`, with no original/translation authored in the generated work archive. None is in the sealed 36-original pilot or the separate 15-original PR228 research supplement. **All four are already excluded from the user-visible catalog** by `data/editorial/reviews/curated428_final_scope_decisions_20261130.json` and `CatalogRepository.excludedScopeIds`: the Argentine and Swedish entries commemorate deaths of named people; the two Philippine entries have official-identity/recurrence conflicts. The Qwen inventory now reports them as excluded, not as translation work.

## Root cause and repair

The older read-only Qwen inventory accepted a retired historical work ID only if recorded in the **170-record legacy bulk proposal manifest**, but the publisher also accepts an explicit, independently source-pinned **32-record outside-queue recovery registry**. The latest failed Qwen workflow `46525626567` stopped with exactly these 32 registered IDs marked as unrecognized, without proceeding to any translation.

The repair preserves the old manifest and the immutable 36-original pilot. It expands *read-only source reconciliation* to include exactly 32 independent recovery registry records, each with a provenance path, Git blob SHA, canonical cohort, six locales and explicit no-certification flags. Every outside-queue retired ID additionally requires an **exact content-pack `integratedIds` receipt from the same `main` CI run**. Listing a record as research is insufficient proof of runtime publication. Unknown, duplicated, stale-pack or unreceipted IDs must fail closed.

The Development checks workflow now archives `fasttrack_bulk_runtime_import.json` together with its current pending queue and checks the outside-queue retirements against that same runtime. The subsequent Qwen workflow downloads both from the identical completed CI run. Existing source/translation QA and no-auto-publication restrictions remain unchanged.

## Guardrails and acceptance

- No changes to the app's six locale data files, canonical IDs, dates, stories, Android APK or content counts.
- No relaxation of source evidence or source-specific HOLD conditions.
- Preserve the four explicit scope exclusions and their audit ledger; they are contextual in the immutable research cohort, **not missing user-visible stories**.
- No retranslation of stories already promoted to the runtime; the canonical pending queue controls eligibility.
- Tests cover missing receipts, wrong pack versions, duplicates, forged source metadata and an intact 169-ID historical fixture.
- Merge only after exact-head Development checks and review gates pass, and verify post-merge CI. Independently re-run Qwen to confirm it can complete a read-only reconciliation without starting unnecessary language model jobs.

The four residual contextual IDs are **already intentionally hidden**, not a backlog of four publishable stories. Any later change to these scope decisions requires its own audited catalog proposal and source/legal-date verification. No birth/death anniversary should be reintroduced by this pipeline.
