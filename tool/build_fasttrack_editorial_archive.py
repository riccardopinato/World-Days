#!/usr/bin/env python3
"""Build the current pending-ID editorial work archive from post-import runtime truth.

Run AFTER promote_curated_428_fasttrack_bulk_v1.py --publish. No text is
fabricated, translated or published by this tool. Existing user content is
never overwritten; incremental work merges by canonical ID.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANGS = ("en", "it", "es", "fr", "de", "pt")
# Native-language originals may be outside the six display locales.
SOURCE_LANGS = frozenset(("en", "it", "es", "fr", "de", "pt", "ar", "zh", "ru", "ja", "ko", "hi", "nl", "el", "he", "sw", "tr", "pl", "cs", "sk", "hu", "ro", "bg", "uk", "th", "vi", "id", "ms", "fa", "ur", "bn", "ta", "si", "am", "km", "lo", "my", "ne", "hy", "ka", "az", "sq", "sr", "hr", "bs", "mn", "is", "da", "sv", "no", "fi", "et", "lv", "lt", "mt", "ga", "cy", "eu", "ca", "gl", "mk", "sl", "af", "so", "ps"))
CONTEXT = "AI_CONTEXTUAL_SIX_LOCALE"
DEFAULT_PATH = ROOT / "build" / "fasttrack_archive_173" / "editorial_work_archive.json"
DEFAULT_RESEARCH = ROOT / "data/editorial/reviews/fasttrack_bulk_originals_pilot_20261129.json"
DEFAULT_RECOVERED_RESEARCH = ROOT / "data/editorial/reviews/fasttrack_bulk_originals_recovered_pr228_20261130.json"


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


def validate_research_seed(oid, seed):
    locale = seed.get("originalLocale")
    if locale not in SOURCE_LANGS:
        raise ValueError(f"unsupported or missing original source language: {oid}")
    if not isinstance(seed.get("original"), str) or len(seed["original"].strip()) < 165:
        raise ValueError(f"missing original text: {oid}")
    evidence = seed.get("sourceEvidence")
    if not isinstance(evidence, list) or not evidence:
        raise ValueError(f"missing source evidence: {oid}")
    for source in evidence:
        if not isinstance(source, dict) or not isinstance(source.get("url"), str) or not source["url"].startswith("https://"):
            raise ValueError(f"missing HTTPS evidence: {oid}")
        # A document's language is about the document actually used, not the
        # country's official language nor the language of an aggregator.
        source_locale = source.get("documentLocale")
        if source_locale not in SOURCE_LANGS:
            raise ValueError(f"missing institutional document language: {oid}")
        if source.get("sourceRelation") not in ("DIRECT_NATIVE_LANGUAGE_DOCUMENT", "TRANSLATED_INSTITUTIONAL_DOCUMENT", "OTHER_LANGUAGE_RESEARCH"):
            raise ValueError(f"unsupported source relation: {oid}")
    if seed.get("runtimePublished") or seed.get("humanCertified"):
        raise ValueError(f"unsupported certification or publication: {oid}")
    if seed.get("originalKind") != "ORIGINAL_EDITORIAL_SYNTHESIS":
        raise ValueError(f"original must be an editorial synthesis, not assumed institutionally authored: {oid}")
    if not any(e["documentLocale"] == locale and e["sourceRelation"] == "DIRECT_NATIVE_LANGUAGE_DOCUMENT" for e in evidence):
        raise ValueError(f"original language not backed by a same-language institutional source: {oid}")



def combine_research_sources(primary, recovered, cohort_ids):
    """Preserve sealed 36-original pilot; append PR228 research only in memory.

    Duplicate IDs, provenance changes and out-of-cohort drafts fail closed.
    Does not publish or certify content.
    """
    if recovered is None:
        return primary
    if primary is None or len(primary.get("records", [])) != 36:
        raise ValueError("expected unchanged 36-original pilot")
    if (recovered.get("schemaVersion") != 1
            or recovered.get("mode") != "WORLD_DAYS_PR228_RECONCILED_RESEARCH_ONLY"
            or recovered.get("status") != "HOLD_PENDING_TRANSLATIONS_AND_DOMAIN_QA"
            or recovered.get("sourcePR") != 228
            or recovered.get("sourceHead") != "f7d996083ef42b30691a4248bc5debe879474b25"
            or recovered.get("count") != len(recovered.get("records", []))
            or recovered["count"] != 15):
        raise ValueError("unapproved recovered-research provenance or count")
    pilot = primary["records"]
    extension = recovered["records"]
    pilot_ids = [r["id"] for r in pilot]
    additional_ids = [r["id"] for r in extension]
    if len(set(pilot_ids + additional_ids)) != 51:
        raise ValueError("duplicate IDs across preserved research sources")
    if set(additional_ids) - set(cohort_ids):
        raise ValueError("recovered research outside canonical 428 cohort")
    for row in extension:
        validate_research_seed(row["id"], row)
        if row.get("translations") not in ({}, None):
            raise ValueError("recovered research translations need separate QA")
    return {"records": pilot + extension}


def build_archive(packs, cohorts, published, previous=None, research=None,
                  allow_runtime_published_research=False):
    pending = pending_ids(packs, cohorts, published)
    # The pending size must shrink when a reviewed story becomes part of the
    # published catalog; the historical 173 figure is not a permanent quota.
    if not 0 <= len(pending) <= 428:
        raise ValueError("invalid post-import pending count")
    prev = {} if previous is None else {x["id"]: x for x in previous["records"]}
    if len(prev) != (len(previous["records"]) if previous else 0):
        raise ValueError("duplicate IDs in previous work archive")
    if set(prev) - set(pending):
        raise ValueError("old work archive contains now-published or unknown IDs; reconcile before regeneration")
    seeds = {} if research is None else {r["id"]: r for r in research["records"]}
    if research is not None and len(seeds) != len(research["records"]):
        raise ValueError("duplicate IDs in source research corpus")
    retired_seeds = set(seeds) - set(pending)
    if retired_seeds:
        if not allow_runtime_published_research or not retired_seeds <= set(published):
            raise ValueError(f"research seed not pending: {sorted(retired_seeds)}")
        # These originals remain in the immutable pilot source ledger, and
        # their actual six-locale published prose is available in the runtime.
        # Only the pending queue drops them; no source is deleted or retranslated.
        seeds = {oid: row for oid, row in seeds.items() if oid in pending}
    for oid, seed in seeds.items():
        validate_research_seed(oid, seed)
    records = []
    for oid in pending:
        previous_row = prev.get(oid, {})
        seed = seeds.get(oid, {})
        # A queued previous row may contain null originalLocale, or legacy
        # default 'en'; neither is evidence of an authored English draft.
        if seed and previous_row.get("original"):
            if previous_row["original"] != seed["original"]:
                raise ValueError(f"source revision conflicts with existing draft: {oid}")
            if previous_row.get("originalLocale") not in (None, seed["originalLocale"]):
                raise ValueError(f"source-language revision conflicts with existing draft: {oid}")
        old = dict(seed)
        for key, value in previous_row.items():
            if key == "originalLocale" and not previous_row.get("original"):
                continue
            if key in ("original", "originalKind", "sourceEvidence", "notes") and not value and seed:
                continue
            old[key] = value
        locales = old.get("translations", {})
        if not isinstance(locales, dict) or set(locales) - set(LANGS):
            raise ValueError(f"invalid locales: {oid}")
        original = old.get("original")
        if original is not None and not isinstance(original, str):
            raise ValueError(f"invalid original: {oid}")
        evidence = old.get("sourceEvidence", [])
        if not isinstance(evidence, list):
            raise ValueError(f"invalid evidence: {oid}")
        state = "TRANSLATIONS_DRAFT" if len(locales) == len(LANGS) else (
            "ORIGINAL_DRAFT" if original else "QUEUED_FOR_RESEARCH")
        records.append({
            "id": oid,
            "cohort": cohorts[oid],
            "state": state,
            "originalLocale": old.get("originalLocale"),
            "originalKind": old.get("originalKind"),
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
    parser.add_argument("--research", type=Path, default=DEFAULT_RESEARCH, help="Source-grounded original research seed")
    parser.add_argument("--recovered-research", type=Path, default=DEFAULT_RECOVERED_RESEARCH,
                        help="Separately preserved PR228 originals, research only")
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
    runtime_report = read(ROOT / "reports/editorial_curated_428_origin_research/fasttrack_bulk_runtime_import.json")
    assert runtime_report["contentPackVersion"] == manifest["contentPackVersion"]
    published = set(runtime_report["integratedIds"])
    assert len(published) == runtime_report["integratedNew"]
    # Original 281-ID queue and separately approved outside-queue dossiers
    # are distinct immutable source pools. Both must be provenance-pinned.
    recovery = read(ROOT / "data/editorial/reviews/curated428_outside_queue_research_3_20261130.json")
    assert recovery["mode"] == "WORLD_DAYS_OUTSIDE_ORIGINAL_ALLOWLIST_INDEPENDENT_SOURCE_RECOVERY_HOLD"
    legacy_ids = {row["id"] for row in manifest["records"]}
    recovered_ids = {row["id"] for row in recovery["records"]}
    assert len(recovered_ids) == len(recovery["records"]) == 32
    assert not (legacy_ids & recovered_ids)
    assert published <= legacy_ids | recovered_ids
    assert recovered_ids <= set(cohorts)
    # A manifest is a queue of source dossiers, NOT evidence of publication:
    # five generic-source entries can legitimately remain HOLD.
    packs = {loc: read(ROOT / f"assets/data/editorial_{loc}.json") for loc in LANGS}
    previous = read(a.previous) if a.previous else None
    research = read(a.research) if a.research.is_file() else None
    recovered = read(a.recovered_research) if a.recovered_research.is_file() else None
    research = combine_research_sources(research, recovered, cohorts)
    archive = build_archive(packs, cohorts, published, previous, research,
                            allow_runtime_published_research=True)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(archive, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # Fast Track IA 2.0: register every remaining original in a single,
    # deterministic queue, without treating queued IDs as authored content.
    queue = {
        "schemaVersion": 1,
        "mode": "WORLD_DAYS_FAST_TRACK_V2_COMPLETE_REMAINING_ORIGINALS",
        "totalPending": len(archive["records"]),
        "originalsAlreadyDrafted": sum(bool(r["original"]) for r in archive["records"]),
        "originalsStillToWrite": sum(not bool(r["original"]) for r in archive["records"]),
        "records": [
            {
                "id": r["id"],
                "cohort": r["cohort"],
                "state": r["state"],
                "originalWritten": bool(r["original"]),
                "translationCount": len(r["translations"]),
            }
            for r in archive["records"]
        ],
    }
    queue_path = a.out.parent / "fasttrack_v2_complete_remaining_queue.json"
    queue_path.write_text(json.dumps(queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("FASTTRACK_BULK_ARCHIVE_PILOT", json.dumps({
        "pending": archive["pendingCount"], "integratedAlready": archive["integratedAlready"],
        "originalsWritten": sum(bool(r["original"]) for r in archive["records"]),
        "translationsWritten": sum(len(r["translations"]) for r in archive["records"]),
        "output": str(a.out)
    }))


if __name__ == "__main__":
    main()
