#!/usr/bin/env python3
"""Reusable, append-only Fast Track IA batch importer and fast source preflight.

The manifest is cumulative. Each PR can append 1..100+ disjoint records without
creating another Python importer. Every source is pinned by its exact Git blob SHA.
Offline structural checks do not constitute independent historical certification.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from fasttrack_curated_428_qc import audit_row

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets/data"
REPORT = ROOT / "reports/editorial_curated_428_origin_research"
MANIFEST = ROOT / "data/editorial/reviews/fasttrack_bulk_manifest_v1.json"
OUTPUT = REPORT / "fasttrack_bulk_runtime_import.json"
LANGS = ("en", "it", "es", "fr", "de", "pt")
CONTEXT = "AI_CONTEXTUAL_SIX_LOCALE"
REVIEWED = "AI_SOURCE_REVIEWED_SIX_LOCALE"
BASE_CONTEXTUAL = 206
BASE_RICH = 741
BASE_IMPORTED = 222
YEAR = re.compile(r"(?<!\d)(?:1\d{3}|20\d{2})(?!\d)")
PACK = re.compile(r"^[A-Za-z0-9._-]{1,60}$")


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def write(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def blob_sha(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def source_queue():
    blocks = []
    for no in (1, 2, 3):
        data = load(ROOT / f"data/editorial/waves/curated_428_unwritten_fasttrack_block_0{no}.json")
        ids = data["canonicalIds"]
        assert len(ids) == data["count"] and len(set(ids)) == len(ids), f"block {no}"
        blocks.extend(ids)
    assert len(set(blocks)) == len(blocks), "duplicate canonical queue IDs"
    return set(blocks)


def canonical_cohorts():
    """Authoritative cohort membership from generated 428-ID research queues."""
    expected = {1: 100, 2: 100, 3: 100, 4: 100, 5: 28}
    result = {}
    for number, size in expected.items():
        doc = load(REPORT / f"cohort_{number:02d}_ordered_ids.json")
        ids = doc["ids"]
        assert len(ids) == size and len(set(ids)) == size
        for oid in ids:
            assert oid not in result, "duplicate across authoritative cohorts"
            result[oid] = number
    assert len(result) == 428
    return result


def manifest_records():
    m = load(MANIFEST)
    assert m["schemaVersion"] == 1 and m["mode"] == "WORLD_DAYS_CUMULATIVE_FASTTRACK_BULK_V1"
    assert m["humanCertified"] is False
    assert m["baselineContentPackVersion"] == "2026.11.27.21"
    assert PACK.fullmatch(m["contentPackVersion"])
    assert m["contentPackVersion"] != m["baselineContentPackVersion"]
    records = m["records"]
    assert isinstance(records, list) and 1 <= len(records) <= 428
    ids = [r["id"] for r in records]
    assert len(set(ids)) == len(ids), "one source per canonical ID"
    allowed = source_queue()
    assert set(ids) <= allowed, sorted(set(ids) - allowed)
    for record in records:
        rel = Path(record["sourceFile"])
        assert not rel.is_absolute() and ".." not in rel.parts
        assert rel.parts[:3] == ("data", "editorial", "waves")
        assert rel.parts[3] in ("curated_428_wave01_sources", "curated_428_wave02_sources")
        assert rel.suffix == ".json" and isinstance(record.get("sourcePR"), int)
        assert re.fullmatch(r"[a-f0-9]{40}", record["sourceBlobSha"])
        assert record["humanSignoff"] is False
    # Separate recovery gate: immutable original queue remains unchanged.
    recovered = recovery_records(set(ids), allowed)
    return m, sorted(records + recovered, key=lambda x: x["id"])


RECOVERY_REGISTRY = ROOT / "data/editorial/reviews/curated428_outside_queue_research_3_20261130.json"


def recovery_records(legacy_ids, legacy_allowlist):
    """Explicit, pinned outside-queue dossiers; never widen the legacy allowlist."""
    ledger = load(RECOVERY_REGISTRY)
    assert ledger["schemaVersion"] == 1
    assert ledger["mode"] == "WORLD_DAYS_OUTSIDE_ORIGINAL_ALLOWLIST_INDEPENDENT_SOURCE_RECOVERY_HOLD"
    assert ledger["state"] == "PREPARED_SOURCE_MATERIAL_NOT_RUNTIME_INTEGRATED"
    records = ledger["records"]
    assert len(records) == 32 and len({r["id"] for r in records}) == 32
    output = []
    for r in records:
        assert r["id"] not in legacy_ids and r["id"] not in legacy_allowlist
        assert r["review"] == "AI_PRIMARY_EVIDENCE_AND_SIX_LOCALE_CLAIM_REVIEW"
        assert set(r["locales"]) == set(LANGS) and r["runtimeIntegrated"] is False
        assert r["humanCertified"] is False
        assert r["canonicalCohort"] in (1, 2, 3, 4, 5)
        assert re.fullmatch(r"[a-f0-9]{40}", r["sourceBlobSha"])
        path = Path(r["sourceFile"])
        assert not path.is_absolute() and ".." not in path.parts
        assert path.parts[:3] == ("data", "editorial", "waves")
        assert path.suffix == ".json"
        output.append({
            "id": r["id"], "sourceFile": r["sourceFile"],
            "sourceBlobSha": r["sourceBlobSha"], "sourcePR": 255,
            "sourceReview": r["review"], "humanSignoff": False,
            "recoveredOutsideQueue": True,
            "expectedRecoveryCohort": r["canonicalCohort"],
        })
    return output


def inspect_source(item):
    path = ROOT / item["sourceFile"]
    assert path.is_file(), f"missing source {path}"
    raw = path.read_bytes()
    assert blob_sha(raw) == item["sourceBlobSha"], f"source SHA mismatch: {item['id']}"
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("source document root must be a JSON object")
    assert data.get("schemaVersion") == 1 and data.get("id") == item["id"]
    if item.get("recoveredOutsideQueue"):
        assert data.get("cohort") == item["expectedRecoveryCohort"], item["id"]
    else:
        assert data.get("cohort") in (2, 3, 4, 5), f"invalid cohort for {item['id']}"
    assert set(data.get("narratives", {})) == set(LANGS), item["id"]
    assert all(isinstance(t, str) and len(t.strip()) >= 165 for t in data["narratives"].values())
    assert data.get("runtimeRichEditorialApproved") is not True
    assert data.get("status") == "AI_DRAFT_SIX_LOCALE_SOURCE_CHECKED_NOT_RUNTIME_PUBLISHED"
    return data



RECOVERED_REVIEW_REGISTRY = ROOT / "data/editorial/reviews/qwen_24_recovered_source_review.json"


def source_recovery_approved(item, data):
    """AI-reviewed, exact-source-ID waiver ONLY for the legacy pending-review flag.

    The immutable source document remains HOLD as provenance. No source lacking
    a matching explicit review record may be promoted by this waiver.
    """
    if item.get("sourceReview") != "AI_REVIEWED_RECOVERED_PRIMARY_SOURCE_BULK":
        return False
    if not RECOVERED_REVIEW_REGISTRY.is_file():
        return False
    review = load(RECOVERED_REVIEW_REGISTRY)
    if review.get("mode") != "QWEN_36_ORIGINALS_24_SELECTIVE_AI_SOURCE_REVIEW":
        return False
    approvals = {x["id"]: x for x in review.get("records", [])}
    if len(approvals) != len(review.get("records", [])):
        return False
    row = approvals.get(item["id"], {})
    if not (row.get("sourceBlobSha") == item.get("sourceBlobSha")
            and row.get("decision") == "AI_REVIEWED_SOURCE_CHRONOLOGY_AND_LOCALE_PARITY"
            and row.get("humanSignoff") is False
            and data.get("scopeDecision", {}).get("state") == "HOLD"
            and data.get("scopeDecision", {}).get("reason") ==
                "DIRECT_CLAIM_AND_TRANSLATION_REVIEW_REQUIRED"
            and data.get("documentedIntroductionYear") is None
            and data.get("qwenRecovery", {}).get("autoApproved") is False):
        return False
    years = set(YEAR.findall(data["narratives"]["en"]))
    claims = {y for src in data.get("sourceEvidence", [])
              for y in YEAR.findall(src.get("claim", ""))}
    if not years or years - claims:
        return False
    if any(set(YEAR.findall(data["narratives"][locale])) != years
           for locale in LANGS):
        return False
    return True


SECONDARY_REWRITE_REGISTRY = ROOT / "data/editorial/reviews/qwen_secondary_five_primary_rewrites_20261130.json"


def secondary_qwen_source_rewrite_approved(item, data):
    """Fail closed for all five Qwen secondary source rewrites by exact Git blob.

    Original Qwen translations remain research-only HOLD. The new primary-source
    authored narratives must have separate documentary evidence and identical
    historical-year anchors in all six locales. A citation URL is a research
    lead, never an expert certification.
    """
    if item.get("sourceReview") != "AI_SOURCE_VERIFIED_QWEN_SECONDARY_REWRITE":
        return False
    if not SECONDARY_REWRITE_REGISTRY.is_file():
        return False
    reg = load(SECONDARY_REWRITE_REGISTRY)
    if (reg.get("mode") != "QWEN_SECONDARY_FIVE_OFFICIAL_SOURCE_REWRITE_20261130"
            or reg.get("publicationAuthorizedByLedgerAlone") is not False
            or reg.get("humanExpertCertified") is not False):
        return False
    approvals = {x["id"]: x for x in reg.get("records", [])}
    if len(approvals) != len(reg.get("records", [])) or len(approvals) != 5:
        return False
    review = approvals.get(item["id"], {})
    if not (review.get("sourceBlobSha") == item.get("sourceBlobSha")
            and review.get("decision") == "AI_PRIMARY_EVIDENCE_AND_SIX_LOCALE_CLAIM_REVIEW"
            and review.get("externalHumanCertified") is False
            and set(review.get("locales", [])) == set(LANGS)):
        return False
    secondary = data.get("qwenSecondaryDiscovery", {})
    if not (secondary.get("candidateId") == item["id"]
            and secondary.get("draftDisposition") ==
                "REPLACED_BY_NEW_PRIMARY_SOURCE_BASED_NARRATIVE"
            and secondary.get("automaticQwenDraftPublished") is False
            and secondary.get("humanCertified") is False):
        return False
    if data.get("review") != "AI_REVIEWED" or data.get("documentedIntroductionYear") is not None:
        return False
    sources = data.get("sourceEvidence", [])
    if len(sources) < 2:
        return False
    if any(src.get("verificationStatus") != "PRIMARY_SOURCE_FOUND_WEB_REVIEW"
           or urlsplit(src.get("url", "")).scheme != "https"
           or len(src.get("claim", "")) < 55 for src in sources):
        return False
    years = set(YEAR.findall(data.get("narratives", {}).get("en", "")))
    claimed = {year for src in sources for year in YEAR.findall(src["claim"])}
    if not years or years - claimed:
        return False
    if any(set(YEAR.findall(data["narratives"].get(loc, ""))) != years
           for loc in LANGS):
        return False
    return True


def decisions_for_record(data, item, catalog, locale_lookup, expected_cohorts):
    oid = item["id"]
    if expected_cohorts.get(oid) != data.get("cohort"):
        return "HOLD_CANONICAL_COHORT_MISMATCH", {"expected": expected_cohorts.get(oid), "source": data.get("cohort")}
    if oid not in catalog:
        return "HOLD_NOT_IN_RUNTIME_CATALOG", {}
    if any(locale_lookup[loc][oid]["status"] != CONTEXT for loc in LANGS):
        return "HOLD_ALREADY_RICH", {}
    if data.get("qwenSecondaryDiscovery") or item.get("sourceReview") == "AI_SOURCE_VERIFIED_QWEN_SECONDARY_REWRITE":
        if not secondary_qwen_source_rewrite_approved(item, data):
            return "HOLD_UNREVIEWED_QWEN_SECONDARY_REWRITE", {}
    waived_scope_hold = source_recovery_approved(item, data)
    if data.get("scopeDecision", {}).get("state") in ("HOLD", "EXCLUDE") and not waived_scope_hold:
        return "HOLD_DOCUMENTED_SCOPE", data["scopeDecision"]
    reason = str(data.get("holdReason") or "")
    if reason:
        # Only logistical holds (ledger, SHA, importer, QA) can be discharged
        # by this exact source-pinned run. Historical or legal holds persist.
        technical = any(p in reason.lower() for p in ("ledger", "sha pin", "source sha", "runtime importer"))
        if not technical:
            return "HOLD_UNRESOLVED_SOURCE_REASON", {"reason": reason}
    qa = audit_row(data, catalog)
    if waived_scope_hold and qa["flags"] == ["SCOPE_HOLD"] and not qa["errors"] and not qa["reviews"]:
        # Clear only the exact, historically pending direct-review flag after
        # exact blob + per-ID research gate. All other QA findings still HOLD.
        qa["flags"] = []
        qa["outcome"] = "OFFLINE_QA_PASS_SOURCE_AND_SEMANTIC_REVIEW_REQUIRED"
    # The generic QC flags any non-MM-DD date for recurrence inspection. For a
    # documented and *exactly* canonical movable rule this lone review flag is
    # discharged here; all other source/semantic issues remain HOLD/REVIEW.
    calendar_review_only = (
        qa["outcome"] == "REVIEW"
        and not qa["errors"] and not qa["flags"]
        and set(qa["reviews"]) == {"DATE_NEEDS_RECURRENCE_CHECK"}
        and canonical_date_matches(data.get("date"), catalog[oid].get("recurrenceRules", []))
    )
    if qa["outcome"] != "OFFLINE_QA_PASS_SOURCE_AND_SEMANTIC_REVIEW_REQUIRED" and not calendar_review_only:
        return "HOLD_SOURCE_OR_STRUCTURAL_QA", qa
    y = {loc: sorted(set(YEAR.findall(data["narratives"][loc]))) for loc in LANGS}
    if len({tuple(v) for v in y.values()}) != 1:
        return "HOLD_HISTORICAL_YEAR_PARITY", y
    if len({data["narratives"][loc].strip().casefold() for loc in LANGS}) != len(LANGS):
        return "HOLD_TRANSLATION_FALLBACK", {}
    sources = data["sourceEvidence"]
    if not sources or any(
        not isinstance(s, dict)
        or not str(s.get("verificationStatus", "")).endswith("_WEB_REVIEW")
        or urlsplit(str(s.get("url", ""))).scheme != "https"
        or len(str(s.get("claim", "")).strip()) < 35
        for s in sources
    ):
        return "HOLD_EVIDENCE_FORMAT", {}
    rules = catalog[oid].get("recurrenceRules", [])
    if not canonical_date_matches(data.get("date"), rules):
        return "HOLD_CANONICAL_DATE_OR_MOVING_RULE", {
            "proposedDate": data.get("date"), "canonicalRules": rules,
        }
    if catalog[oid].get("countries") and data.get("country") not in catalog[oid]["countries"]:
        return "HOLD_COUNTRY_SCOPE", {}
    return "AI_EDITORIAL_REVIEWED_READY_FOR_APP_IMPORT", {"sourceBlobSha": item["sourceBlobSha"]}



MONTH_NAMES = ("", "JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE",
               "JULY", "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER")
WEEKDAY_NAMES = ("", "MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY",
                 "SATURDAY", "SUNDAY")
ORDINAL_NAMES = ("", "FIRST", "SECOND", "THIRD", "FOURTH", "FIFTH")


def canonical_date_matches(date_code, recurrence_rules):
    """Match canonical recurrence only, never infer an unknown legal date.

    Exact supported labels are source-reviewed recurrence *codes*, not a sample
    occurrence that would turn a movable holiday into a fixed-date rule.
    """
    if not isinstance(date_code, str):
        return False
    for rule in recurrence_rules:
        kind = rule.get("kind")
        try:
            if kind == "FIXED_RANGE":
                start_month, start_day = int(rule["startMonth"]), int(rule["startDay"])
                end_month, end_day = int(rule["endMonth"]), int(rule["endDay"])
                if (1 <= start_month <= 12 and 1 <= end_month <= 12
                        and 1 <= start_day <= 31 and 1 <= end_day <= 31):
                    if date_code == (
                        f"RANGE_{start_month:02d}-{start_day:02d}_"
                        f"{end_month:02d}-{end_day:02d}"
                    ):
                        return True
                continue
            month = int(rule["month"])
            if not (1 <= month <= 12):
                continue
            if kind == "FIXED_DATE":
                if date_code == f'{month:02d}-{int(rule["day"]):02d}':
                    return True
            elif kind == "NTH_WEEKDAY":
                w, n = int(rule["weekday"]), int(rule["occurrence"])
                if 1 <= w <= 7 and 1 <= n <= 5:
                    if date_code == f"{ORDINAL_NAMES[n]}_{WEEKDAY_NAMES[w]}_{MONTH_NAMES[month]}":
                        return True
            elif kind == "LAST_WEEKDAY":
                w = int(rule["weekday"])
                if 1 <= w <= 7 and date_code == f"LAST_{WEEKDAY_NAMES[w]}_{MONTH_NAMES[month]}":
                    return True
            elif kind == "WEEKDAY_ON_OR_AFTER":
                w, day = int(rule["weekday"]), int(rule["day"])
                if 1 <= w <= 7 and day > 1:
                    if date_code == f"FIRST_{WEEKDAY_NAMES[w]}_AFTER_{MONTH_NAMES[month]}_{day - 1}":
                        return True
        except (KeyError, TypeError, ValueError):
            continue
    return False


def inspect_sources_independently(items):
    """Pin SHA for each source and put a damaged record on HOLD, not the batch."""
    rows, bad = {}, {}
    for item in items:
        try:
            rows[item["id"]] = inspect_source(item)
        except (AssertionError, OSError, ValueError, UnicodeError, KeyError, TypeError) as exc:
            bad[item["id"]] = {"error": type(exc).__name__,
                               "reason": str(exc)[:240]}
    return rows, bad


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--publish", action="store_true")
    opts = parser.parse_args()
    if opts.preflight == opts.publish:
        parser.error("Choose exactly --preflight or --publish")
    manifest, items = manifest_records()
    rows, source_holds = inspect_sources_independently(items)
    if opts.preflight:
        print("FASTTRACK_BULK_PREFLIGHT_PASS", json.dumps({
            "sourcePinned": len(rows), "sourceHold": len(source_holds),
            "sixLocaleTexts": len(rows) * len(LANGS),
            "holdIds": sorted(source_holds),
            "version": manifest["contentPackVersion"],
            "scope": "MANIFEST_AND_SOURCE_STRUCTURAL_ONLY_NOT_RUNTIME_CERTIFICATION",
        }, sort_keys=True))
        return
    official = load(ASSETS / "official_core.json")
    assert official["datasetVersion"] == manifest["baselineContentPackVersion"]
    assert len(official["records"]) == 947
    catalog = {r["id"]: r for r in official["records"]}
    expected_cohorts = canonical_cohorts()
    packs = {loc: load(ASSETS / f"editorial_{loc}.json") for loc in LANGS}
    locale_lookup = {}
    canonical_order = None
    for loc, doc in packs.items():
        ids = [r["observanceId"] for r in doc["entries"]]
        assert len(ids) == len(set(ids)) == doc["entryCount"] == 947
        assert sum(r["status"] == CONTEXT for r in doc["entries"]) == BASE_CONTEXTUAL
        if canonical_order is None:
            canonical_order = ids
        else:
            assert ids == canonical_order, "six-locale runtime order drift"
        locale_lookup[loc] = {r["observanceId"]: r for r in doc["entries"]}
    selected = {}
    decisions = []
    for item in items:
        oid = item["id"]
        if oid in source_holds:
            result, details = "HOLD_SOURCE_INTEGRITY", source_holds[oid]
        else:
            try:
                result, details = decisions_for_record(
                    rows[oid], item, catalog, locale_lookup, expected_cohorts
                )
            except (AssertionError, KeyError, TypeError, ValueError) as exc:
                result, details = "HOLD_RECORD_QA", {
                    "error": type(exc).__name__, "reason": str(exc)[:240]
                }
        decisions.append({"id": oid, "outcome": result, "details": details,
                          "sourcePR": item["sourcePR"]})
        if result == "AI_EDITORIAL_REVIEWED_READY_FOR_APP_IMPORT":
            selected[oid] = (rows[oid], item)
    for loc, doc in packs.items():
        for oid, (row, item) in selected.items():
            dest = locale_lookup[loc][oid]
            assert dest["status"] == CONTEXT
            dest["origin"] = row["narratives"][loc].strip()
            dest["status"] = REVIEWED
            dest["sourcePolicy"] = ("Fast Track AI: source-scoped institutional dossier, pinned Git blob, "
                                    "six-locale parity and per-ID QA; no human expert certificate.")
            dest["lastReviewedAt"] = "2026-11-29"
            dest["institutionalSourceUrls"] = [s["url"] for s in row["sourceEvidence"]]
            dest["aiEditorialProvenance"] = {
                "reviewLevel": "AI_EDITORIAL_REVIEWED",
                "reviewDate": "2026-11-29",
                "sourceResearchFile": item["sourceFile"],
                "sourceResearchBlobSha": item["sourceBlobSha"],
                "humanSignoff": False,
                "everyHistoricalAssertionIndependentlyVerified": False,
            }
        doc["datasetVersion"] = manifest["contentPackVersion"]
    official["datasetVersion"] = manifest["contentPackVersion"]
    write(ASSETS / "official_core.json", official)
    for loc, doc in packs.items():
        write(ASSETS / f"editorial_{loc}.json", doc)
    origin_idx = ASSETS / "origin_review_index.json"
    if origin_idx.exists():
        orig = load(origin_idx)
        orig["datasetVersion"] = manifest["contentPackVersion"]
        write(origin_idx, orig)
    idx_path = REPORT / "index.json"
    idx = load(idx_path)
    assert idx["contextualOriginPending"] == BASE_CONTEXTUAL
    assert idx["nonContextualRich"] == BASE_RICH
    previous = set(idx["fastTrackIntegratedIds"])
    assert len(previous) == BASE_IMPORTED and not (set(selected) & previous)
    idx["fastTrackIntegratedIds"] = sorted(previous | set(selected))
    idx["contextualOriginPending"] = BASE_CONTEXTUAL - len(selected)
    idx["notYetPersonallyResearched"] = BASE_CONTEXTUAL - len(selected)
    idx["nonContextualRich"] = BASE_RICH + len(selected)
    for oid, (row, _) in selected.items():
        country = row["country"]
        assert idx["countriesPending"][country] > 0, country
        idx["countriesPending"][country] -= 1
    write(idx_path, idx)
    report = {
        "schemaVersion": 1,
        "mode": "WORLD_DAYS_CUMULATIVE_FASTTRACK_BULK_V1",
        "contentPackVersion": manifest["contentPackVersion"],
        "sourceDossiers": len(items),
        "sixLocaleTexts": len(items) * 6,
        "integratedNew": len(selected),
        "heldNew": len(items) - len(selected),
        "previouslyIntegrated": BASE_IMPORTED,
        "newTotalIntegrated": BASE_IMPORTED + len(selected),
        "richEditorialAfter": BASE_RICH + len(selected),
        "contextualAfter": BASE_CONTEXTUAL - len(selected),
        "integratedIds": sorted(selected),
        "holdIds": sorted({item["id"] for item in items} - set(selected)),
        "decisions": decisions,
        "humanSignoff": False,
        "physicalRelease": False,
        "sourceScope": "AI/source-reviewed; not external human certification",
    }
    write(OUTPUT, report)
    print("FASTTRACK_BULK_INTEGRATION_RESULT", json.dumps({
        "candidates": len(items),
        "integrated": len(selected),
        "hold": len(items) - len(selected),
        "total": BASE_IMPORTED + len(selected),
        "pack": manifest["contentPackVersion"],
    }, sort_keys=True))
    # Diagnostic only: this is derived from the exact post-import runtime state.
    # It neither changes the canonical allowlist nor waives individual QA gates.
    remaining_ids = sorted(oid for oid in expected_cohorts
                           if oid in locale_lookup["en"]
                           and locale_lookup["en"][oid]["status"] == CONTEXT)
    print("FASTTRACK_BULK_PENDING_CONTEXTUAL_IDS", json.dumps({
        "count": len(remaining_ids), "ids": remaining_ids,
    }, sort_keys=True))
    scope = load(ROOT / "data/editorial/reviews/curated428_final_scope_decisions_20261130.json")
    assert scope["mode"] == "WORLD_DAYS_CURATED428_FINAL_SCOPE_DECISIONS"
    assert scope["sourceDatasetsPreserved"] is True
    assert scope["excludedCount"] == 4 and scope["retainedWithCorrectionCount"] == 2
    excluded_ids = set(scope["excludedFromUserVisibleCatalog"])
    assert len(excluded_ids) == 4 and excluded_ids <= set(expected_cohorts)
    assert len(expected_cohorts) == 428
    in_scope_remaining = sorted(set(remaining_ids) - excluded_ids)
    assert BASE_IMPORTED + len(selected) + len(in_scope_remaining) == 424, (
        "every approved in-scope ID must be integrated or individually pending"
    )
    print("FASTTRACK_BULK_IN_SCOPE_RESULT", json.dumps({
        "sourceCohort": 428,
        "scopeExcluded": 4,
        "eligible": 424,
        "integrated": BASE_IMPORTED + len(selected),
        "pending": len(in_scope_remaining),
        "pendingIds": in_scope_remaining,
        "excludedIds": sorted(excluded_ids),
    }, sort_keys=True))
    for decision in decisions:
        print("FASTTRACK_BULK_RECORD", json.dumps(decision, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
