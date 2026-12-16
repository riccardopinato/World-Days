#!/usr/bin/env python3
"""Source-locked, monotonic reconciliation for Qwen historical review ledgers.

Never replace a 270-PASS review with an incomplete checkpoint. Every retained
and newly accepted translation is revalidated against the immutable 100-ID
original English/Italian source. QA != human historical certification.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import tempfile
import os
import sys

# Direct script entrypoint and python -m must resolve the same package root.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tool.fasttrack_qwen_gold_history import (
    QA, HOLD, SOURCE_SHA, SOURCE_VERSION, TARGETS, validate, quality
)

from tool.gold_history_source_successor import KEY as SUCCESSOR_KEY, archived_row_hash

MODE = "GOLD_HISTORICAL_STORY_QWEN_100_REVIEW_ONLY"


def checked(review: dict, original: dict) -> dict:
    src = {r["observanceId"]: r for r in validate(original)}
    if (review.get("schemaVersion") != 1
            or review.get("mode") != MODE
            or review.get("sourceMainSha") != SOURCE_SHA
            or review.get("sourceCatalogVersion") != SOURCE_VERSION
            or review.get("eligibleSourceIds") != 100
            or review.get("publicationAuthorized") is not False
            or review.get("runtimePublished") is not False
            or review.get("humanCertified") is not False):
        raise ValueError("UNTRUSTED_OR_CHANGED_REVIEW")
    rows = review.get("records", [])
    if len(rows) != 100 or {x.get("observanceId") for x in rows} != set(src):
        raise ValueError("REVIEW_SOURCE_ID_SET_MISMATCH")
    if len({x["observanceId"] for x in rows}) != 100:
        raise ValueError("DUPLICATE_REVIEW_ID")
    by_id = {}
    passing = 0
    for row in rows:
        rid = row["observanceId"]
        original_row = src[rid]
        if (row.get("sourceSha256") != original_row["researchInputSha256"]
                or row.get("sources") != original_row["research"]["sourceUrls"]
                or row.get("runtimePublished") is not False):
            raise ValueError("REVIEW_SOURCE_EVIDENCE_CHANGED:" + rid)
        langs = row.get("locales")
        if not isinstance(langs, dict) or set(langs) - set(TARGETS):
            raise ValueError("REVIEW_UNKNOWN_LANGUAGE:" + rid)
        for lang, local in langs.items():
            if local.get("status") == QA:
                verdict = quality(original_row["research"]["source"]["en"],
                                  local.get("translation"), lang)
                if verdict != QA:
                    raise ValueError("FORGED_QA:" + rid + ":" + lang + ":" + verdict)
                passing += 1
            elif local.get("status") != HOLD:
                raise ValueError("UNSUPPORTED_REVIEW_STATUS:" + rid + ":" + lang)
        by_id[rid] = row
    if review.get("localePairsPassingQa") != passing:
        raise ValueError("REVIEW_QA_COUNTER_DRIFT")
    return by_id


def monotonic_merge(source: dict, previous: dict, candidate: dict) -> dict:
    old = checked(previous, source)
    fresh = checked(candidate, source)
    if any(SUCCESSOR_KEY in row for row in old.values()):
        from tool.qa_gold_history_review import inspect
        inspect(source, previous)
    merged = {}
    for rid in sorted(old):
        a, b = old[rid], fresh[rid]
        locales = {}
        for lang in TARGETS:
            prior, current = a["locales"].get(lang), b["locales"].get(lang)
            if prior and prior["status"] == QA:
                # A passing original is immutable, even when a later
                # interrupted run supplied a HOLD or an alternate draft.
                locales[lang] = prior
            elif current and current["status"] == QA:
                locales[lang] = current
            else:
                locales[lang] = current or prior or {
                    "status": HOLD, "translation": None,
                    "issues": ["NO_AI_TRANSLATION_COMPLETED"],
                }
        missing = [lang for lang in TARGETS if locales[lang]["status"] != QA]
        merged[rid] = {
            "observanceId": rid, "sourceSha256": a["sourceSha256"],
            "sources": a["sources"], "locales": locales,
            "pendingLocales": missing,
            "status": "REVIEW_READY_HOLD_PUBLICATION" if not missing else "HOLD_PARTIAL",
            "runtimePublished": False,
        }
        if SUCCESSOR_KEY in b and (SUCCESSOR_KEY not in a or b[SUCCESSOR_KEY] != a[SUCCESSOR_KEY]):
            raise ValueError("RECOVERY_CANNOT_ADMIT_SOURCE_SUCCESSOR:" + rid)
        if SUCCESSOR_KEY in a:
            if archived_row_hash(merged[rid]) != archived_row_hash(a):
                raise ValueError("RECOVERY_CHANGED_ARCHIVED_SOURCE_SUCCESSOR_ROW:" + rid)
            merged[rid][SUCCESSOR_KEY] = a[SUCCESSOR_KEY]
    passing = sum(x["status"] == QA for entry in merged.values()
                  for x in entry["locales"].values())
    old_pass = previous["localePairsPassingQa"]
    if passing < old_pass:
        raise ValueError("MONOTONIC_QA_REGRESSION")
    ready = sum(not entry["pendingLocales"] for entry in merged.values())
    if ready < previous["fourLocaleReadyIds"]:
        raise ValueError("MONOTONIC_FULL_STORY_REGRESSION")
    out = {
        "schemaVersion": 1, "mode": MODE,
        "sourceMainSha": SOURCE_SHA, "sourceCatalogVersion": SOURCE_VERSION,
        "eligibleSourceIds": 100, "fourLocaleReadyIds": ready,
        "localePairsPassingQa": passing, "localePairsRemaining": 400-passing,
        "runtimePublished": False, "publicationAuthorized": False,
        "humanCertified": False,
        "records": [merged[rid] for rid in sorted(merged)],
    }
    # Revalidate the actual recombined file, not just its individual parts.
    checked(out, source)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--previous", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    source = json.loads(args.source.read_text(encoding="utf-8"))
    before = json.loads(args.previous.read_text(encoding="utf-8"))
    incoming = json.loads(args.candidate.read_text(encoding="utf-8"))
    result = monotonic_merge(source, before, incoming)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix=".gold-story-monotonic-", dir=args.out.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(result, stream, ensure_ascii=False, indent=2, sort_keys=True)
            stream.write("\n")
        os.replace(temp, args.out)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)
    print("GOLD_QWEN_MONOTONIC_MERGE", json.dumps({
        "priorPass": before["localePairsPassingQa"],
        "newPass": result["localePairsPassingQa"],
        "newlyRecovered": result["localePairsPassingQa"]-before["localePairsPassingQa"],
        "readySourceIds": result["fourLocaleReadyIds"],
        "published": False,
    }, sort_keys=True))


if __name__ == "__main__":
    main()
