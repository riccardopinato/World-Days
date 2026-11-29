# World Days — Fast Track IA 2.0 source-only staging

Candidate source code: `riccardopinato/App-Factory-Core` commit
`bffec76e3f448997f045de3bce463be1d2148002`,
`reference_engines/fast_track/fast_track_v2.py`,
Git blob `32c976231ae0a27e5a6e0cb2545f45a6243e8878`.\n\n**Local security/reliability delta relative to that pinned original:** reject\nnon-string/unhashable worker IDs before set operations, so one malicious or\nmalformed record is isolated on HOLD; resolve executables found through PATH\nbefore hashing their bytes, so changing worker code invalidates stale staging.\nBoth fixes are regression-tested and do not claim changes to central Core.

This step **does not write or translate histories**. It stages previously AI-authored,
source-pinned narratives from the existing cumulative manifest using a real,
locally executed worker, with parallel batches, source-code fingerprint cache,
immutable IDs and per-ID HOLD isolation. It is not a new importer.

Run `python3 tool/stage_world_days_fasttrack_v2.py --limit 100 --batch-size 25 --workers 4`.
Up to 100 canonical IDs per invocation; disjoint `--offset` windows for larger queues.
Staging is under ignored `build/fasttrack_v2/` and never changes installed
assets or user-owned state. A second identical run reuses the fingerprint cache.
Changes to the worker or any source content automatically invalidate affected cache keys.

The existing `tool/promote_curated_428_fasttrack_bulk_v1.py --publish` and
`tool/validate_fasttrack_bulk_v1.py` remain the **only publication/review**
path, enforcing source-specific institutional evidence, canonical recurrence,
six-locale QA and historical-year parity. Successful 2.0 staging is
`STAGED_PENDING_DOMAIN_QA`, not published content, an LLM invocation, human
certification, signed APK, web deployment or physical acceptance.

Current generation worker is intentionally NOT configured: an arbitrary offline
template must not be presented as AI research. Actual new historical prose is
authored and source-checked upstream before staging. Future external generation
workers require an explicit privacy/source/right-to-use and QA review.
