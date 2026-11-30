#!/usr/bin/env python3
"""Fail-closed primary-evidence and six-locale runtime gate for four Qwen reviews.

This audit checks institutional origin, exact Git blob identity, chronology,
canonical dates and actual six-locale import. It does NOT certify every
historical assertion or turn secondary Qwen excerpts into primary evidence.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets/data"
MANIFEST = ROOT / "data/editorial/reviews/fasttrack_bulk_manifest_v1.json"
REPORT = ROOT / "reports/editorial_curated_428_origin_research/qwen_four_primary_import.json"
LOCALES = ("en", "it", "es", "fr", "de", "pt")
YEAR = re.compile(r"(?<!\d)[12]\d{3}(?!\d)")
CASES = {
    "ba-dfat-national-day": {"country": "BA", "date": "11-25",
        "year": {"1943"}, "hosts": {"msb.gov.ba", "fmon.gov.ba"}, "cohort": 3},
    "ck-dfat-national-day": {"country": "CK", "date": "08-04",
        "year": {"1965"}, "hosts": {"www.pmoffice.gov.ck"}, "cohort": 4},
    "ec-dfat-national-day": {"country": "EC", "date": "05-24",
        "year": {"1822"}, "hosts": {"www.cancilleria.gob.ec", "www.asambleanacional.gob.ec"}, "cohort": 4},
    "gw-dfat-national-day": {"country": "GW", "date": "09-24",
        "year": {"1973", "1974"}, "hosts": {"www.presidencia.gw", "digitallibrary.un.org"}, "cohort": 4},
}


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def blob_sha(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def validate_source(oid, entry, source, catalog=None):
    spec = CASES[oid]
    assert entry["id"] == oid and entry["sourcePR"] == 235
    assert entry["humanSignoff"] is False
    assert entry["sourceReview"] == "AI_PRIMARY_EVIDENCE_AND_SIX_LOCALE_CLAIM_REVIEW"
    file = ROOT / entry["sourceFile"]
    assert entry["sourceFile"].startswith("data/editorial/waves/curated_428_wave02_sources/")
    assert file.is_file() and blob_sha(file.read_bytes()) == entry["sourceBlobSha"], oid
    assert source["schemaVersion"] == 1 and source["id"] == oid
    assert source["country"] == spec["country"] and source["date"] == spec["date"]
    assert source["cohort"] == spec["cohort"]
    assert source["documentedIntroductionYear"] is None, "do not infer holiday legislation from historical year"
    assert source["status"] == "AI_DRAFT_SIX_LOCALE_SOURCE_CHECKED_NOT_RUNTIME_PUBLISHED"
    assert source["review"] == "AI_REVIEWED"
    assert source["runtimeRichEditorialApproved"] is False
    evidence = source["sourceEvidence"]
    assert len(evidence) >= 1
    assert {urlsplit(v["url"]).hostname for v in evidence} == spec["hosts"], oid
    for v in evidence:
        parsed = urlsplit(v["url"])
        assert parsed.scheme == "https" and parsed.path not in ("", "/"), oid
        assert v["verificationStatus"] == "PRIMARY_SOURCE_FOUND_WEB_REVIEW"
        assert len(v["claim"]) >= 65
        assert set(YEAR.findall(v["claim"])) & spec["year"], (oid, "missing year in source claim")
    assert set(source["narratives"]) == set(LOCALES)
    years = None
    translations = set()
    for locale in LOCALES:
        prose = source["narratives"][locale].strip()
        assert len(prose) >= 165 and "INSUFFICIENT_EVIDENCE" not in prose, (oid, locale)
        dates = set(YEAR.findall(prose))
        assert dates == spec["year"], (oid, locale, dates, spec["year"])
        if years is None:
            years = dates
        else:
            assert years == dates
        translations.add(prose.casefold())
    assert len(translations) == 6, "English fallback or duplicated translation"
    if catalog is not None:
        canonical = catalog[oid]
        assert spec["country"] in canonical.get("countries", []), oid
        assert any(z.get("kind") == "FIXED_DATE" and
                   f'{int(z["month"]):02d}-{int(z["day"]):02d}' == spec["date"]
                   for z in canonical["recurrenceRules"]), (oid, "canonical date conflict")
    return source


def review_sources(manifest, catalog=None):
    indexed = {x["id"]: x for x in manifest["records"]}
    assert len(indexed) == len(manifest["records"]), "duplicate IDs"
    assert set(CASES) <= set(indexed), "missing primary dossiers"
    validated = {}
    for oid in sorted(CASES):
        entry = indexed[oid]
        validated[oid] = validate_source(oid, entry, load(ROOT / entry["sourceFile"]), catalog)
    return validated


def inspect_runtime(sources):
    official = load(ASSETS / "official_core.json")
    catalog = {x["id"]: x for x in official["records"]}
    assert len(catalog) == len(official["records"]) == 947
    for oid, source in sources.items():
        spec = CASES[oid]
        assert spec["country"] in catalog[oid]["countries"]
    manifest = load(MANIFEST)
    assert official["datasetVersion"] == manifest["contentPackVersion"]
    report = load(ROOT / "reports/editorial_curated_428_origin_research/fasttrack_bulk_runtime_import.json")
    assert set(CASES) <= set(report["integratedIds"]), "one or more sources were held rather than imported"
    expected_contextual = 428 - (222 + len(report["integratedIds"]))
    assert report["contextualAfter"] == expected_contextual
    canonical_order = None
    for loc in LOCALES:
        pack = load(ASSETS / ("editorial_" + loc + ".json"))
        records = pack["entries"]
        ids = [r["observanceId"] for r in records]
        assert pack["datasetVersion"] == official["datasetVersion"]
        assert len(ids) == len(set(ids)) == pack["entryCount"] == 947
        if canonical_order is not None:
            assert ids == canonical_order, "six-locale runtime ordering drift"
        canonical_order = ids
        index = {x["observanceId"]: x for x in records}
        assert sum(x["status"] == "AI_CONTEXTUAL_SIX_LOCALE" for x in records) == expected_contextual
        for oid, source in sources.items():
            item = index[oid]
            assert item["status"] == "AI_SOURCE_REVIEWED_SIX_LOCALE"
            assert item["origin"] == source["narratives"][loc].strip(), (oid, loc)
            assert set(item["institutionalSourceUrls"]) == {x["url"] for x in source["sourceEvidence"]}
            assert item["aiEditorialProvenance"]["sourceResearchBlobSha"] == next(
                m["sourceBlobSha"] for m in manifest["records"] if m["id"] == oid)
            assert item["aiEditorialProvenance"]["humanSignoff"] is False
    return {"schemaVersion": 1, "sourceReviewed": len(sources),
            "sixLocaleTexts": len(sources) * len(LOCALES),
            "primarySourceRecords": sorted(sources),
            "historicalYearParity": True,
            "contextualAfter": expected_contextual,
            "catalogTotal": 947, "runtimePublishedSourceReview": True,
            "expertHumanSignoff": False, "scope": "PRIMARY_WEB_SOURCE_LINKS_AI_REVIEWED_NO_EXTERNAL_EXPERT_CERTIFICATION"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-only", action="store_true")
    parser.add_argument("--runtime", action="store_true")
    args = parser.parse_args()
    if args.source_only == args.runtime:
        parser.error("specify either --source-only or --runtime")
    manifest = load(MANIFEST)
    sources = review_sources(manifest)
    if args.runtime:
        report = inspect_runtime(sources)
    else:
        report = {"schemaVersion": 1, "sourceReviewed": len(sources),
                  "sixLocaleTexts": 24, "institutionalEvidencePreserved": True,
                  "runtimePromoted": False}
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("QWEN_PRIMARY_FOUR_REVIEW", json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
