#!/usr/bin/env python3
"""Source-only Fast Track 2.0 staging of existing World Days authored dossiers.

No LLM service, translations, runtime publication, human certification,
or modification of canonical content. Concurrency isolates faulty source
records; the established publish importer performs separate domain QA.
"""
import argparse
import json
from pathlib import Path
import sys

from fasttrack_v2_engine import run, write_json
from promote_curated_428_fasttrack_bulk_v1 import (
    LANGS, inspect_sources_independently, manifest_records,
)

ROOT = Path(__file__).resolve().parents[1]
WORKER = ROOT / "tool" / "world_days_fasttrack_v2_worker.py"
DEFAULT_CACHE = ROOT / "build" / "fasttrack_v2" / "cache.json"
DEFAULT_REPORT = ROOT / "build" / "fasttrack_v2" / "report.json"
DEFAULT_STAGING = ROOT / "build" / "fasttrack_v2" / "staging.json"


def stage_existing(limit=500, offset=0, cache=None, batch_size=25, workers=4):
    if limit < 1 or limit > 1000 or offset < 0:
        raise ValueError("only deterministic logical windows of 1..1000 IDs")
    manifest, items = manifest_records()
    items = items[offset:offset + limit]
    sources, broken = inspect_sources_independently(items)
    records = [{
        "id": item["id"],
        "payload": {
            "sourceRecord": sources[item["id"]],
            "sourceBlobSha": item["sourceBlobSha"],
            "sourcePR": item["sourcePR"],
        }
    } for item in items if item["id"] in sources]
    data = {"schemaVersion": 1, "privacy": "PUBLIC_EDITORIAL",
            "locales": list(LANGS), "records": records}
    report, updated, staged = run(
        data, cache or {},
        [sys.executable, str(WORKER)],
        worker_version="world-days-previously-authored-v1",
        batch_size=batch_size, workers=workers,
    )
    hold = {**{k: {"code": "HOLD_SOURCE_INTEGRITY", **v}
                for k, v in broken.items()}, **report["holdById"]}
    report.update({
        "sourceManifestVersion": manifest["contentPackVersion"],
        "canonicalInputWindow": len(items),
        "stagedPreviouslyAuthored": len(staged),
        "authoredOrTranslatedByThisWorker": 0,
        "domainReviewedByThisEngine": 0,
        "appIntegrated": 0,
        "hold": len(hold),
        "holdById": dict(sorted(hold.items())),
        "scope": "SOURCE_ONLY_STAGING_NOT_RUNTIME_PUBLICATION",
    })
    return report, updated, staged


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--limit", type=int, default=500)
    p.add_argument("--offset", type=int, default=0)
    p.add_argument("--batch-size", type=int, default=25)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--cache", type=Path, default=DEFAULT_CACHE)
    p.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    p.add_argument("--staging", type=Path, default=DEFAULT_STAGING)
    a = p.parse_args()
    cache = json.loads(a.cache.read_text(encoding="utf-8")) if a.cache.is_file() else {}
    report, updated, staged = stage_existing(
        limit=a.limit, offset=a.offset, cache=cache,
        batch_size=a.batch_size, workers=a.workers,
    )
    write_json(a.cache, updated)
    write_json(a.report, report)
    write_json(a.staging, {
        "schemaVersion": 1,
        "status": "STAGED_PENDING_DOMAIN_QA",
        "reviewAuthority": "WORLD_DAYS_DOMAIN_IMPORTER_REQUIRED",
        "records": staged,
    })
    print("WORLD_DAYS_FASTTRACK_V2_STAGING", json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
