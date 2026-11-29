#!/usr/bin/env python3
"""Build a single 173-ID editorial work archive from post-import runtime truth.

Run AFTER promote_curated_428_fasttrack_bulk_v1.py --publish. No text is
fabricated, translated or published by this tool. Existing user content is
never overwritten; incremental work merges by canonical ID.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANGS = ("en", "it", "es", "fr", "de", "pt")
CONTEXT = "AI_CONTEXTUAL_SIX_LOCALE"
DEFAULT_PATH = ROOT / "build" / "fasttrack_archive_173" / "editorial_work_archive.json"


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def pending_ids(packs, cohorts, published):
    lookup = {}
    for locale in LANGS:
        entries = packs[locale]["entries"]
        ids = [row["observanceId"] for row in entries]
        if len(set(ids)) != len(ids):
            raise ValueError(f"duplicate editorial IDs: {locale}")
        lookup[locale] = {r["observanceId"]: r for r in entries}
    all_ids = set(cohorts)
    if len(all_ids) != 428:
        raise ValueError("expected exactly 428 distinct cohort IDs")
    if set(published) - all_ids:
        raise ValueError("manifest has IDs outside 428 cohorts")
    pending = []
    for oid in sorted(all_ids):
        statuses = [lookup[loc][oid]["status"] for loc in LANGS]
        if len(set(statuses)) != 1:
            raise ValueError(f"six-locale status mismatch: {oid}")
        if statuses[0] == CONTEXT:
            if oid in published:
                raise ValueError(f"published item still contextual: {oid}")
            pending.append(oid)
    return pending


def build_archive(packs, cohorts, published, previous=None):
    pending = pending_ids(packs, cohorts, published)
    if len(pending) != 173:
        raise ValueError(f"expected 173 pending stories, found {len(pending)}")
    prev = {} if previous is None else {x["id"]: x for x in previous["records"]}
    if len(prev) != (len(previous["records"]) if previous else 0):
        raise ValueError("duplicate IDs in previous work archive")
    if set(prev) - set(pending):
        raise ValueError("old work archive contains now-published or unknown IDs; reconcile before regeneration")
    records = []
    for oid in pending:
        old = prev.get(oid, {})
        locales = old.get("translations", {})
        if not isinstance(locales, dict) or set(locales) - set(LANGS):
            raise ValueError(f"invalid locales: {oid}")
        original = old.get("original")
        if original is not None and not isinstance(original, str):
            raise ValueError(f"invalid original: {oid}")
        evidence = old.get("sourceEvidence", [])
        if not isinstance(evidence, list):
            raise ValueError(f"invalid evidence: {oid}")
        state = "TRANSLATIONS_DRAFT" if len(locales) == 6 else (
            "ORIGINAL_DRAFT" if original else "QUEUED_FOR_RESEARCH")
        records.append({
            "id": oid,
            "cohort": cohorts[oid],
            "state": state,
            "originalLocale": old.get("originalLocale", "en"),
            "original": original,
            "translations": locales,
            "sourceEvidence": evidence,
            "documentedIntroductionYear": old.get("documentedIntroductionYear"),
            "notes": old.get("notes", ""),
            "runtimePublished": False,
            "humanCertified": False
        })
    return {
        "schemaVersion": 1,
        "mode": "WORLD_DAYS_BULK_AUTHOR_TRANSLATE_THEN_INTEGRATE_PILOT",
        "source": "POST_IMPORT_SIX_LOCALE_RUNTIME_STATUS",
        "locales": list(LANGS),
        "pendingCount": len(records),
        "integratedAlready": 428 - len(records),
        "records": records
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT_PATH)
    parser.add_argument("--previous", type=Path, help="Reuse work-in-progress prose by ID")
    a = parser.parse_args()
    cohorts = {}
    for n in range(1, 6):
        f = ROOT / f"reports/editorial_curated_428_origin_research/cohort_{n:02d}_ordered_ids.json"
        ids = read(f)["ids"]
        if len(ids) != len(set(ids)):
            raise ValueError(f"duplicate IDs in cohort {n}")
        for oid in ids:
            if oid in cohorts:
                raise ValueError(f"duplicate ID across cohorts: {oid}")
            cohorts[oid] = n
    manifest = read(ROOT / "data/editorial/reviews/fasttrack_bulk_manifest_v1.json")
    published = {row["id"] for row in manifest["records"]}
    packs = {loc: read(ROOT / f"assets/data/editorial_{loc}.json") for loc in LANGS}
    previous = read(a.previous) if a.previous else None
    archive = build_archive(packs, cohorts, published, previous)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(archive, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("FASTTRACK_BULK_ARCHIVE_PILOT", json.dumps({
        "pending": archive["pendingCount"], "integratedAlready": archive["integratedAlready"],
        "originalsWritten": sum(bool(r["original"]) for r in archive["records"]),
        "translationsWritten": sum(len(r["translations"]) for r in archive["records"]),
        "output": str(a.out)
    }))


if __name__ == "__main__":
    main()
