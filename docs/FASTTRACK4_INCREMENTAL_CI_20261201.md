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
