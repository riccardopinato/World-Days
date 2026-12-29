#!/usr/bin/env python3
"""World Days Fast Track 4.1 per-campaign/per-locale SHA256 rehearsal.

Reads the existing 41 primary-originator six-language admissions from source,
never writes catalog, never approves an observance or external provenance.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
LANGS = ("en", "it", "es", "fr", "de", "pt")
CORE = ROOT / "build/fasttrack4_core/capability/fasttrack4"
INPUT = ROOT / "data/intake/fasttrack3_primary_global41_20261201.json"


def adapt(row: dict) -> dict:
    key = row.get("id")
    if not isinstance(key, str) or not key:
        raise ValueError("Missing canonical ID")
    if row.get("publicationAuthorized") is not False:
        raise ValueError(key + ": unauthorized source publication flag")
    draft = row.get("editorialDrafts")
    if not isinstance(draft, dict) or set(draft) != set(LANGS):
        raise ValueError(key + ": incomplete six-language draft")
    facts = {k: v for k, v in row.items()
             if k not in ("editorialDrafts", "editorialOriginEn", "editorialStatus",
                          "publicationAuthorized")}
    return {
        "id": key, "status": "RESEARCH_ONLY",
        "approvedForRuntime": False,
        "canonical": facts,
        "sources": [{"ref": row.get("sourceUrl")}],
        "rights": {"originator": row.get("primaryOriginatorHost"),
                   "officiality": row.get("authority", {}).get("officiality"),
                   "sourceVerifiedByThisAdapter": False},
        "sourceRevision": row.get("sourceReviewedOn"),
        "locales": {lang: draft.get(lang) for lang in LANGS}
    }


def records(root: Path = ROOT) -> list[dict]:
    obj = json.loads((root / "data/intake/fasttrack3_primary_global41_20261201.json").read_text(
        encoding="utf-8"))
    if (obj.get("schemaVersion") != 1
        or obj.get("publicationAuthorized") is not False
        or obj.get("count") != len(obj.get("records", []))
        or set(obj.get("locales", [])) != set(LANGS)):
        raise ValueError("Unapproved source admission scope")
    return [adapt(x) for x in obj["records"]]


def run(root: Path = ROOT, engine_dir: Path = CORE,
        previous: Path | None = None, out: Path | None = None) -> dict:
    sys.path.insert(0, str(engine_dir))
    from fasttrack4_engine import canonical, inventory, plan, stage
    current = inventory(records(root))
    older = json.loads(previous.read_text(encoding="utf-8"))["inventory"] if previous else None
    diff = plan(older, current)
    destination = out or root / "build/fasttrack4_world_days"
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "report.json").write_bytes(canonical({
        "app": "WorldDays", "mode": "SOURCE_ONLY_NO_PUBLISH",
        "inventory": current, "plan": diff,
        "originalSourceVerificationBypassed": False,
        "canonicalCatalogChanged": False,
        "runtimePublished": False,
        "aiSourceCertified": False,
        "localModelInferencePerformed": False
    }) + b"\n")
    stage(diff, destination / "cohorts")
    print("WORLD_DAYS_FASTTRACK4", json.dumps({
        "validIds": current["valid"], "held": current["heldCount"],
        "affectedLocales": len(diff["affected"]), "reused": diff["reused"],
        "runtimeChanged": False
    }, sort_keys=True))
    return {"inventory": current, "plan": diff}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--engine-dir", type=Path, default=CORE)
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    run(args.root.resolve(), args.engine_dir.resolve(), args.previous, args.out)


if __name__ == "__main__":
    main()
