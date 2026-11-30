#!/usr/bin/env python3
"""Read-only, lossless census of the complete World Days 173-work legacy queue.

The post-import authoritative queue shrinks with each actual runtime import.
This report reconciles source-authored originals, secondary AI candidates and
their six-locale working QA without changing, certifying, or publishing text.
"""
import argparse
import hashlib
import json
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


def inventory(queue, candidates, qa, originals, manifest):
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
    retired = source_work_ids - set(pending)
    # An ID may be retired only with a traceable source in the manifest.
    # A manifest entry still in the queue is a documented HOLD, not publication.
    unexplained_retirements = retired - set(listed)
    if unexplained_retirements:
        raise ValueError("retired IDs missing manifest proof: " +
                         repr(sorted(unexplained_retirements)))
    missing = set(pending) - (set(primary) | set(drafts))
    if missing:
        raise ValueError("missing pending IDs: " + repr(sorted(missing)))
    # An ID may be historically reviewed while it is now institutionally
    # published; never count it as an outstanding task or a new completed text.
    decisions, counts = [], {}
    for oid in sorted(pending):
        original = primary.get(oid)
        candidate = drafts.get(oid)
        review = reviews.get(oid, {})
        locales = review.get("translations", {}) if isinstance(review.get("translations", {}), dict) else {}
        review_status = review.get("status", "NOT_YET_IN_QA_LEDGER")
        if original:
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
            "listedInManifestButStillPending": oid in listed,
        })
    historic_retired = sorted(retired)
    result = {
        "schemaVersion": 1,
        "mode": "WORLD_DAYS_QWEN_SOURCE_FIRST_READ_ONLY_INVENTORY",
        "canonicalPending": len(pending),
        "historicalWorkIds": len(set(primary) | set(drafts)),
        "previouslyIntegratedSince173Queue": len(historic_retired),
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
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = inventory(
        load(args.queue), load(args.candidates), load(args.qa),
        load(args.originals), load(args.manifest))
    result["sourceSha256"] = {
        k: sha(v) for k, v in (
            ("queue", args.queue), ("candidates", args.candidates),
            ("qa", args.qa), ("originals", args.originals),
            ("manifest", args.manifest))}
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
