#!/usr/bin/env python3
"""Read-only, lossless census of the complete World Days 173-work legacy queue.

The post-import authoritative queue shrinks with each actual runtime import.
This report reconciles source-authored originals, secondary AI candidates and
their six-locale working QA without changing, certifying, or publishing text.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def index(records, name):
    out = {r["id"]: r for r in records}
    if len(out) != len(records):
        raise ValueError(f"{name}: duplicate canonical IDs")
    return out


def inventory(queue, candidates, qa, originals, manifest, recovery=None, runtime=None, scope=None):
    queue_rows = queue["records"]
    if len(queue_rows) != queue["pendingCount"]:
        raise ValueError("queue pendingCount does not match canonical records")
    pending = index(queue_rows, "queue")
    drafts = index(candidates["records"], "candidates")
    reviews = index(qa["records"], "QA")
    primary = index(originals["records"], "source-original pilot")
    # The cumulative manifest is an import *proposal*, not an import receipt:
    # individual source records may remain factual/source HOLD after being listed.
    # The queue comes from six-locale post-import runtime truth in protected CI.
    listed = index(manifest["records"], "bulk proposed manifest")
    if len(primary) != 36:
        raise ValueError("original pilot is not the expected 36 unique authored originals")
    if set(primary) & set(drafts):
        raise ValueError("overlapping source-original and secondary-Qwen IDs")
    source_work_ids = set(primary) | set(drafts)
    missing = set(pending) - source_work_ids
    if missing:
        raise ValueError("missing pending IDs: " + repr(sorted(missing)))
    if (recovery is None) != (runtime is None):
        raise ValueError("outside recovery and post-import runtime receipt must be supplied together")
    outside = {}
    runtime_imported = set()
    if recovery is not None:
        if recovery.get("mode") != "WORLD_DAYS_OUTSIDE_ORIGINAL_ALLOWLIST_INDEPENDENT_SOURCE_RECOVERY_HOLD":
            raise ValueError("unexpected outside-queue source registry")
        outside = index(recovery["records"], "outside-queue source registry")
        if set(outside) & set(listed):
            raise ValueError("duplicate IDs across legacy manifest and outside-queue registry")
        if len(outside) != 32:
            raise ValueError("outside-queue source registry must retain 32 immutable IDs")
        for oid, row in outside.items():
            expected = f"data/editorial/waves/curated_428_wave02_sources/fasttrack_bulk_{oid}.json"
            if row.get("sourceFile") != expected or not re.fullmatch(r"[a-f0-9]{40}", row.get("sourceBlobSha", "")):
                raise ValueError("unverifiable outside-queue source provenance: " + oid)
            if row.get("humanCertified") is not False or row.get("runtimeIntegrated") is not False:
                raise ValueError("outside-queue research cannot claim prior certification: " + oid)
            if row.get("canonicalCohort") not in (1, 2, 3, 4, 5) or set(row.get("locales", [])) != {"en", "it", "es", "fr", "de", "pt"}:
                raise ValueError("outside-queue source lacks canonical locale/cohort scope: " + oid)
        if runtime.get("contentPackVersion") != manifest.get("contentPackVersion"):
            raise ValueError("post-import runtime receipt does not match the manifest content pack")
        integrated = runtime.get("integratedIds")
        if not isinstance(integrated, list) or len(integrated) != len(set(integrated)):
            raise ValueError("missing or duplicate post-import runtime receipts")
        if runtime.get("integratedNew") != len(integrated):
            raise ValueError("post-import runtime receipt count mismatch")
        runtime_imported = set(integrated)
        if runtime_imported - (set(listed) | set(outside)):
            raise ValueError("post-import runtime receipt contains unregistered IDs")
    retired = source_work_ids - set(pending)
    # A source registry is a proposal, never a proof of publication by itself.
    # Runtime truth first retires the ID from the six-locale contextual queue;
    # outside-queue retirees additionally require an exact pack import receipt.
    unexplained_retirements = retired - set(listed) - set(outside)
    if unexplained_retirements:
        raise ValueError("retired IDs missing registered source proof: " +
                         repr(sorted(unexplained_retirements)))
    recovered_retirements = retired & set(outside)
    unreceipted = recovered_retirements - runtime_imported
    if unreceipted:
        raise ValueError("outside-queue retirements missing runtime import receipt: " +
                         repr(sorted(unreceipted)))
    # Scope decisions are separate from source/release status: four historical
    # contextual IDs are explicitly hidden from the user-facing catalogue.
    excluded = set()
    if scope is not None:
        if scope.get("mode") != "WORLD_DAYS_CURATED428_FINAL_SCOPE_DECISIONS":
            raise ValueError("unexpected editorial exclusion registry")
        scope_rows = scope.get("records", [])
        excluded_rows = {row["id"] for row in scope_rows
                         if row.get("decision") == "EXCLUDE_FROM_USER_VISIBLE_CATALOG"}
        excluded = set(scope.get("excludedFromUserVisibleCatalog", []))
        if (len(excluded) != scope.get("excludedCount")
                or excluded != excluded_rows
                or scope.get("publicationAuthorizedByLedgerAlone") is not False):
            raise ValueError("inconsistent non-publication scope exclusion ledger")
    # An ID can be contextual in immutable research cohorts yet intentionally
    # absent from the shipped catalogue; it is not a translation task.
    decisions, counts = [], {}
    for oid in sorted(pending):
        original = primary.get(oid)
        candidate = drafts.get(oid)
        review = reviews.get(oid, {})
        locales = review.get("translations", {}) if isinstance(review.get("translations", {}), dict) else {}
        review_status = review.get("status", "NOT_YET_IN_QA_LEDGER")
        if oid in excluded:
            action = "EXCLUDED_FROM_VISIBLE_CATALOG_NO_EDITORIAL_WORK"
            evidence_count = 0
        elif original:
            action = "TRANSLATE_36_INSTITUTIONAL_SOURCE_ORIGINALS"
            evidence_count = len(original.get("sourceEvidence", []))
        elif candidate.get("status") == "DRAFT_REQUIRES_INSTITUTIONAL_FACT_CHECK_AND_NATIVE_LANGUAGE":
            evidence_count = 0
            if review_status == "QA_TRANSLATIONS_COMPLETE_HOLD_PRIMARY_SOURCES":
                action = "SOURCE_VERIFY_SIX_LOCALE_QWEN_DRAFT"
            elif review_status == "NOT_YET_IN_QA_LEDGER":
                action = "QA_PENDING_QWEN_DRAFT"
            else:
                action = "REPAIR_QWEN_QA_OR_SOURCE_GAP"
        else:
            evidence_count = 0
            action = "RESEARCH_HOLD_NO_USABLE_QWEN_ORIGINAL"
        counts[action] = counts.get(action, 0) + 1
        decisions.append({
            "id": oid, "lane": "PREEXISTING_INSTITUTIONAL_SYNTHESIS" if original else "QWEN_SECONDARY_DISCOVERY",
            "action": action,
            "qwenCandidateStatus": candidate.get("status") if candidate else None,
            "qaStatus": review_status,
            "qaLocalesPresent": sorted(l for l in locales if l in ("en", "it", "es", "fr", "de", "pt")),
            "sourceEvidenceCount": evidence_count,
            "integratedAlready": False,
            "excludedFromVisibleCatalog": oid in excluded,
            "listedInManifestButStillPending": oid in listed,
        })
    historic_retired = sorted(retired)
    result = {
        "schemaVersion": 1,
        "mode": "WORLD_DAYS_QWEN_SOURCE_FIRST_READ_ONLY_INVENTORY",
        "canonicalPending": len(pending),
        "excludedScopePending": len(set(pending) & excluded),
        "editorialEligiblePending": len(set(pending) - excluded),
        "historicalWorkIds": len(set(primary) | set(drafts)),
        "previouslyIntegratedSince173Queue": len(historic_retired),
        "recoveredOutsideQueueRetiredWithRuntimeReceipt": len(recovered_retirements),
        "runtimeReceiptedOutsideQueueIds": sorted(recovered_retirements),
        "manifestListedButStillPending": len(set(pending) & set(listed)),
        "retiredIds": historic_retired,
        "sourceOriginalsAuthoredButUntranslated": len(set(primary) & set(pending)),
        "secondaryQwenCandidatesRemaining": len(set(drafts) & set(pending)),
        "qaRecordsInLedger": len(reviews),
        "qaSixLocaleReadyButInstitutionalSourcesPending": sum(
            x["status"] == "QA_TRANSLATIONS_COMPLETE_HOLD_PRIMARY_SOURCES"
            and x["id"] in pending for x in reviews.values()),
        "actionCounts": dict(sorted(counts.items())),
        "records": decisions,
        "modifiesRuntime": False, "publicationAuthorized": False,
    }
    assert len(result["records"]) == result["canonicalPending"]
    assert sum(counts.values()) == result["canonicalPending"]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--candidates", type=Path, required=True)
    parser.add_argument("--qa", type=Path, required=True)
    parser.add_argument("--originals", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--recovery", type=Path, required=True,
                        help="Immutable outside-queue source registry")
    parser.add_argument("--runtime", type=Path, required=True,
                        help="Exact post-import runtime report from the same main CI run")
    parser.add_argument("--scope", type=Path, required=True,
                        help="Source-pinned decisions excluding non-world-day observances")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = inventory(
        load(args.queue), load(args.candidates), load(args.qa),
        load(args.originals), load(args.manifest),
        recovery=load(args.recovery), runtime=load(args.runtime),
        scope=load(args.scope))
    result["sourceSha256"] = {
        k: sha(v) for k, v in (
            ("queue", args.queue), ("candidates", args.candidates),
            ("qa", args.qa), ("originals", args.originals),
            ("manifest", args.manifest), ("recovery", args.recovery),
            ("runtime", args.runtime), ("scope", args.scope))}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
                        encoding="utf-8")
    print("QWEN_CANONICAL_BULK_INVENTORY", json.dumps({
        k: result[k] for k in ("canonicalPending", "historicalWorkIds",
                               "sourceOriginalsAuthoredButUntranslated",
                               "secondaryQwenCandidatesRemaining",
                               "manifestListedButStillPending",
                               "qaSixLocaleReadyButInstitutionalSourcesPending",
                               "actionCounts")}, sort_keys=True))


if __name__ == "__main__":
    main()
