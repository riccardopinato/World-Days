# Fast Track IA 4.0 — Incremental editorial CI pilot (2026-12-01)

Status: **IMPLEMENTED IN BRANCH / NOT YET CERTIFIED**. Scope: World Days research-only curated dossiers; no app-content publication, API spending, new AI provider, or changes to canonical record counts.

## Authority and source baseline
- Factory: `riccardopinato/App-Factory-Core@376a588608a3bbe32e01262c334e0ee9f6c5e50c` (CURRENT Master v27 / Golden Index v31).
- World Days pilot base: `7f15657b6992ae0ea80f5be8d21e277ac6bb731f`.
- Product Bible: `docs/PRODUCT_BIBLE.txt`; existing Fast Track 3 importers and historical checks remain authoritative.

## Implemented
- `tool/fasttrack4_delta.py`: compare actual base/head Git trees; do not infer changed files from only HEAD^1. Use SHA256 for canonical record JSON and each localized narrative; report new/modified ID and locale deltas and unchanged-locale fingerprints.
- Allowed **FAST** path: added or modified JSON only in `data/editorial/waves/curated_428_wave01_sources/` or `curated_428_wave02_sources/`. Requires exactly six nonempty narratives, source evidence, stable identity, research-only flag, and no modification to immutable factual/source fields. Empty/no-change, deleted, renamed, altered source evidence, code/CI/runtime changes or unavailable revision => **FULL**. Unsafe/malformed source candidate => **BLOCKED**.
- `Development checks` now selects a short source-only validation job for FAST; full existing build, tests, Flutter analysis, Web compilation and optional Android dispatch for FULL.
- `Development validation gate` fails if classification or its selected lane fails. Source-only runs the existing immutable source-blob-pinned bulk preflight plus differential tests; it **does not** claim that content has been imported, source URLs have been verified online, translations have undergone semantic AI QA or a runtime release has passed.
- CI exports `fasttrack4-differential-inventory` with `build/fasttrack4_delta.json`.

## Safety and merge gate
**Do not treat the lean PR check as the final release-quality gate.** Before merging an editorial-only PR, manually run `Development checks` via `workflow_dispatch` **on the exact final PR head branch**; verify the FULL job, final HEAD SHA and combined validation gate. Do not edit that branch after this check without rerunning. The merge commit on `main` also triggers full CI. Existing review, licensing, source and mobile release gates remain in force.

A GitHub branch-protection rule may need to require the combined `Development validation gate` rather than the conditional `validate` job. **This pilot does not modify GitHub branch protection.** Inspect the required-check configuration before relying on the new gate as mandatory.

## What is not yet implemented
- No cache of rebuilt runtime dataset or per-locale verified translation outcomes across jobs. A repeated hash is a work-skip *candidate*, **not proof** that the prior QA is reusable. The implementation is an incremental inventory and CI dispatcher, not a fully incremental catalog compiler.
- No Qwen server deployment or GPU benchmark (requires real local GPU worker, model licensing and resource measurements).
- No event-driven translation/import automation or replacement of historical cohort-specific importers.
- No claim of 30–60 s latency, 25k/50k ID capacity, 8–16 workers or measured speedup until real Actions runs and stress tests.

## Acceptance and rollout
1. New classifier unit tests pass; source-only FAST route and code-change FULL route both have exact-head Actions receipts.
2. Run an unchanged baseline, one edited locale and one source-fact edit in isolated PR test fixtures. Confirm 5 unchanged hashes and one changed locale; confirm FULL on source-fact change.
3. Compare wall-clock with historical 4-minute full run and publish actual timings.
4. Only then extend the incremental compiler to generated catalog assets, using keyed build-artifact integrity and full rebuild equivalence tests; never skip provenance checks because a hash happens to match.
5. Pilot equivalent adapters in Cooking Anime and Art Drift only through their own PRs, Product Bibles and independent tests.

## P1 implementation: historical output snapshot + additive replay

A separate **pilot** workflow (`.github/workflows/fasttrack4-incremental-catalog.yml`) has been introduced; the established `Development checks` remains unchanged as the product release authority. This pilot:

1. Computes a SHA256 fingerprint over checked-out, versioned Python tooling, source catalogs, reports, assets, source-based tests and lockfiles. Unknown source/tool changes invalidate the cache; no reliance on mtime or partial Git history.
2. Splits the existing `tool/fasttrack3_build_all.sh` at the precise first additive import boundary. Reuses only its last validated **947-record historical outputs**, keeping all additive admissions (2 + 5 + 10 + 41), tests and pack generation in the replay stage.
3. Stores a constrained cache of generated JSON assets, reports and intermediate manifests. Restores only after validating path allowlist, source fingerprint, each file SHA256, exact six-locale IDs and baseline count. Corrupt/missing snapshots trigger a historical rebuild instead.
4. Produces a full 1,005-record content pack and compares every generated `assets/data` and `web/content` file SHA256 against a **second complete rebuild in an independent clean Git worktree**. Non-identical output fails the pilot; source mutation, app publication and automatic merging are not authorized.
5. Archives the exact fingerprint, cache hit/miss, output digest map, full-build equivalence evidence and final record count.

This is meaningful **stage-level incremental compilation**, not yet a per-ID runtime import optimizer: the historical stage is reusable when versioned inputs are unchanged, while an admitted cohort always reruns the additive stage. The first run should be a cache MISS; a second run with identical source fingerprint should be a verified HIT. No real performance gain should be claimed until both runs and full-vs-incremental equivalence pass on GitHub Actions.

For safety, cache snapshots are only an optimization: never use this pilot to skip final authoritative AppLab/Android, legal/source, full CI, Play release or merge-review gates. The 1,005 count is tied to the currently verified source contract and must be revised deliberately with the next admitted cohort; unknown counts are blocked rather than silently accepted.

## Prima prova reale — cold cache, 1 dicembre 2026

- [GitHub Actions #46645667470](https://github.com/riccardopinato/World-Days/actions/runs/46645667470): **PASS** sul commit `40a0a03f72aeaccd7ed8c39f8e9de1250711c25b`.
- Cache iniziale: **MISS**; snapshot storico creato con **98 file JSON / 23.037.537 byte non compressi**, SHA256 degli input `88a3cd1fac064bf0d4492aba2755e3085ed56be1f0280f4cc157ba227095930c`.
- Ricostruzione finale: **1.005 record canonici**.
- Confronto indipendente: **12 file `assets/data` e `web/content` perfettamente identici per SHA256 alla full build pulita**.
- Cache GitHub archiviata con successo. Questa è una prova cold **di correttezza, non ancora un benchmark di riuso**.
