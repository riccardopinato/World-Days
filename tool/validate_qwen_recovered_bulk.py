#!/usr/bin/env python3
"""Independent source/locale/ID gate for reviewed recovered Qwen source stories."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
APPROVALS = ROOT / "data/editorial/reviews/qwen_24_recovered_source_review.json"
MANIFEST = ROOT / "data/editorial/reviews/fasttrack_bulk_manifest_v1.json"
REPORT = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_bulk_runtime_import.json"
LANGS = ("en", "it", "es", "fr", "de", "pt")
YEAR = re.compile(r"(?<!\d)[1-9]\d{2,3}(?!\d)")
KNOWN_BAD = set()


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def blob_sha(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def source_check():
    review = load(APPROVALS)
    manifest = load(MANIFEST)
    records = {x["id"]: x for x in review["records"]}
    holds = {x["id"] for x in review["holds"]}
    assert len(records) == 36 and len(holds) == 0 and not (set(records) & holds)
    assert holds == KNOWN_BAD and review["publicationAuthorized"] is False
    assert len({x["id"] for x in manifest["records"]}) == len(manifest["records"])
    manifest_by_id = {x["id"]: x for x in manifest["records"]}
    assert set(records) <= set(manifest_by_id)
    for oid, row in records.items():
        m = manifest_by_id[oid]
        assert m["sourceReview"] == "AI_REVIEWED_RECOVERED_PRIMARY_SOURCE_BULK"
        assert m["sourceBlobSha"] == row["sourceBlobSha"]
        path = ROOT / m["sourceFile"]
        assert path.is_file() and blob_sha(path.read_bytes()) == m["sourceBlobSha"]
        src = load(path)
        assert src["id"] == oid and src["status"] == "AI_DRAFT_SIX_LOCALE_SOURCE_CHECKED_NOT_RUNTIME_PUBLISHED"
        assert src["scopeDecision"]["state"] == "HOLD"
        assert src["scopeDecision"]["reason"] == "DIRECT_CLAIM_AND_TRANSLATION_REVIEW_REQUIRED"
        assert src["documentedIntroductionYear"] is None
        assert src["qwenRecovery"]["autoApproved"] is False
        assert row["humanSignoff"] is False and m["humanSignoff"] is False
        assert len(src["sourceEvidence"]) >= 1
        for lead in src["sourceEvidence"]:
            u = urlsplit(lead["url"])
            assert u.scheme == "https" and u.hostname and u.path not in ("", "/")
            assert lead["verificationStatus"] == "PRIMARY_INSTITUTIONAL_WEB_REVIEW"
            assert len(lead["claim"]) >= 55
        assert set(src["narratives"]) == set(LANGS)
        yrs = set(YEAR.findall(src["narratives"]["en"]))
        claim_years = {y for lead in src["sourceEvidence"] for y in YEAR.findall(lead["claim"])}
        assert yrs and not (yrs - claim_years), (oid, "source claim years")
        for lang in LANGS:
            v = src["narratives"][lang].strip()
            assert len(v) >= 165 and set(YEAR.findall(v)) == yrs, (oid, lang, "year or length")
        assert len({src["narratives"][lang].strip().casefold() for lang in LANGS}) == 6
        assert not re.search(r"\b(?:Jamaa bin Mohammed|British-Malay|Karađorđevo|Kravec|General Intelligence Agency)\b",
                             src["narratives"]["en"], re.I)
    return review


def runtime_check(review):
    result = load(REPORT)
    manifest = load(MANIFEST)
    approved = {x["id"] for x in review["records"]}
    imported = set(result["integratedIds"]) & approved
    held = approved - imported
    # Other independently gated source-recovery dossiers may be appended
    # to the runtime report without changing the original Qwen manifest.
    recovery = load(ROOT / "data/editorial/reviews/curated428_outside_queue_research_3_20261130.json")
    assert len(result["decisions"]) == len(manifest["records"]) + len(recovery["records"])
    by_id = {x["id"]: x for x in result["decisions"]}
    assert imported == {oid for oid in approved
                        if by_id[oid]["outcome"] == "AI_EDITORIAL_REVIEWED_READY_FOR_APP_IMPORT"}
    assert not (set(x["id"] for x in review["holds"]) & set(result["integratedIds"]))
    assert len(imported) >= 12, ("too few approved records actually imported", sorted(held))
    for loc in LANGS:
        pack = load(ROOT / f"assets/data/editorial_{loc}.json")
        by = {x["observanceId"]: x for x in pack["entries"]}
        for oid in imported:
            src = load(ROOT / next(x["sourceFile"] for x in manifest["records"] if x["id"] == oid))
            assert by[oid]["origin"] == src["narratives"][loc].strip()
            assert by[oid]["status"] == "AI_SOURCE_REVIEWED_SIX_LOCALE"
            assert by[oid]["aiEditorialProvenance"]["humanSignoff"] is False
    return {"approved": len(approved), "integrated": len(imported),
            "held": len(held), "holdReasons": {oid: by_id[oid]["outcome"] for oid in sorted(held)},
            "allLocalesVerified": True, "humanCertified": False}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-only", action="store_true")
    parser.add_argument("--runtime", action="store_true")
    args = parser.parse_args()
    if args.source_only == args.runtime:
        parser.error("choose --source-only or --runtime")
    review = source_check()
    if args.runtime:
        summary = runtime_check(review)
    else:
        summary = {"approved": len(review["records"]), "excluded": len(review["holds"]),
                   "runtimePublished": False}
    print("QWEN_RECOVERY_BULK_GATE", json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
