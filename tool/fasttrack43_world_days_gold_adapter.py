#!/usr/bin/env python3
"""World Days Fast Track IA 4.3: source-only 100-history consumer adapter.

Normalizes complete source evidence and all six locale slots for the central
Core 4.3 incremental engine. It does NOT translate, publish, or certify.
Missing ES/FR/DE/PT use a clearly tagged English SOURCE fallback, never a
fictitious translation. Only source-matched translations passing the existing
independent QA are candidates for isolated 4.3 QA/cache processing. The original
100-ID envelope retains excluded anniversaries for traceability, not candidacy.

Pin: App-Factory-Core@44bdca48b0c27ee4692780ff666102dac2221b2b
Core module is checked out READ ONLY by CI, not copied into World Days.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any
import sys

# Both project-root import and direct python tool/script.py are supported.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tool.fasttrack_qwen_gold_history import (
    QA, SOURCE_SHA, SOURCE_VERSION, TARGETS, fingerprint, quality, validate
)
from tool.qa_gold_history_review import inspect

LOCALES = ("en", "it", "es", "fr", "de", "pt")
CORE_SHA = "44bdca48b0c27ee4692780ff666102dac2221b2b"
MODE = "WORLD_DAYS_FASTTRACK43_GOLD_HISTORY_100_SOURCE_ONLY"


def sha(value: Any) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True,
                     separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def source_index_id(canonical_id: str) -> str:
    """Keep 120-byte engine key deterministic, preserving the full app ID in facts."""
    key = "days." + canonical_id
    if len(key) <= 120:
        return key
    suffix = "-" + sha(canonical_id)[:12]
    return key[:120 - len(suffix)] + suffix


def adapt(source: dict, review: dict) -> tuple[list[dict], dict]:
    """Fail closed on mismatched source, ID, old approval or untrusted QA."""
    originals = validate(source)
    if (review.get("schemaVersion") != 1
            or review.get("mode") != "GOLD_HISTORICAL_STORY_QWEN_100_REVIEW_ONLY"
            or review.get("sourceMainSha") != SOURCE_SHA
            or review.get("sourceCatalogVersion") != SOURCE_VERSION
            or review.get("eligibleSourceIds") != 100
            or review.get("runtimePublished") is not False
            or review.get("publicationAuthorized") is not False
            or review.get("humanCertified") is not False):
        raise ValueError("FASTTRACK43_UNTRUSTED_OR_CHANGED_REVIEW")
    by_id = {r["observanceId"]: r for r in originals}
    entries = review.get("records", [])
    if len(entries) != 100 or len({e.get("observanceId") for e in entries}) != 100:
        raise ValueError("FASTTRACK43_INCOMPLETE_OR_DUPLICATED_REVIEW")
    reviewed = {r["observanceId"]: r for r in entries}
    if set(reviewed) != set(by_id):
        raise ValueError("FASTTRACK43_SOURCE_ID_SET_MISMATCH")
    independent = inspect(source, review)
    passing_by_id = {r["observanceId"]: set(r["completeTargetLocales"])
                     for r in independent["records"]}

    normalized = []
    actual = {lang: 0 for lang in TARGETS}
    fallback = {lang: 0 for lang in TARGETS}
    structural_count = 0
    for rid in sorted(by_id):
        original = by_id[rid]
        dossier = original["research"]
        prior = reviewed[rid]
        if (prior.get("sourceSha256") != original["researchInputSha256"]
                or prior.get("sources") != dossier["sourceUrls"]
                or prior.get("runtimePublished") is not False):
            raise ValueError("FASTTRACK43_ORIGINAL_EVIDENCE_CHANGED:" + rid)
        raw_locale = prior.get("locales")
        if not isinstance(raw_locale, dict) or set(raw_locale) - set(TARGETS):
            raise ValueError("FASTTRACK43_UNKNOWN_REVIEW_LOCALE:" + rid)
        locales = {
            "en": dict(dossier["source"]["en"], displayState="ORIGINAL_EN_SOURCE"),
            "it": dict(dossier["source"]["it"], displayState="RESEARCHED_IT_SOURCE"),
        }
        for lang in TARGETS:
            approved = raw_locale.get(lang)
            if approved and approved.get("status") == QA:
                candidate = approved.get("translation")
                if quality(dossier["source"]["en"], candidate, lang) != QA:
                    raise ValueError("FASTTRACK43_FORGED_TRANSLATION_QA:" + rid + ":" + lang)
                structural_count += 1
                if lang in passing_by_id[rid]:
                    # Preserve existing display states/cache keys for good
                    # results. Independent QA is not human certification.
                    locales[lang] = dict(candidate, displayState="QWEN_STRUCTURAL_QA_NOT_HUMAN_CERTIFIED")
                    actual[lang] += 1
                    continue
            # A fallback is not a translated or approved historical account.
            locales[lang] = dict(dossier["source"]["en"], displayState="SOURCE_EN_FALLBACK_HOLD")
            fallback[lang] += 1
        sources = [{"ref": url, "researchInputSha256": original["researchInputSha256"],
                    "pinnedCatalogCommit": SOURCE_SHA} for url in dossier["sourceUrls"]]
        normalized.append({
            "id": source_index_id(rid),
            "status": "RESEARCH_ONLY",
            "approvedForRuntime": False,
            "canonical": {
                "observanceId": rid,
                "originalHistoricalSourceSha256": original["researchInputSha256"],
                "sourceReviewedAt": dossier["reviewedAt"],
                "introducedYear": dossier.get("introducedYear"),
                "firstObservedYear": dossier.get("firstObservedYear"),
            },
            "sources": sources,
            "rights": {"sourceResearchOnly": True, "aiTranslationNotHumanCertified": True,
                       "consumerReviewRequired": True},
            "sourceRevision": "world-days-gold-history:" + SOURCE_SHA
                              + ":" + original["researchInputSha256"],
            "locales": locales,
        })
    if len(normalized) != 100:
        raise ValueError("FASTTRACK43_COUNT_DRIFT")
    if len({item["id"] for item in normalized}) != 100:
        raise ValueError("FASTTRACK43_SOURCE_KEY_COLLISION")
    passing = sum(actual.values())
    if (structural_count != review.get("localePairsPassingQa")
            or passing != independent["localePairsPassingIndependentQa"]
            or passing + sum(fallback.values()) != 400):
        raise ValueError("FASTTRACK43_QA_COUNTS_DRIFT")
    report = {
        "schemaVersion": 1,
        "mode": MODE,
        "factoryBaselineSha": CORE_SHA,
        "appBaselineSha": SOURCE_SHA,
        "catalogVersion": SOURCE_VERSION,
        "sourceIds": 100,
        "normalizedLocaleSlots": 600,
        "originalSourceSlots": 200,
        "candidateTranslatedLocaleSlots": passing,
        "untranslatedFallbackSlots": sum(fallback.values()),
        "archivedStructuralQaLocaleSlots": structural_count,
        "excludedAnniversaryLocaleSlots": independent["issues"].get("EXCLUDED_ANNIVERSARY", 0),
        "candidateByLocale": actual,
        "fallbackByLocale": fallback,
        "sourceSnapshotSha256": sha(source),
        "translationReviewSha256": sha(review),
        "normalizedSnapshotSha256": sha(normalized),
        "sourceHistoryIndependentlyCertified": False,
        "translationsHumanCertified": False,
        "modelInferencePerformed": False,
        "runtimePublished": False,
        "publicationAuthorized": False,
    }
    return normalized, report


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", type=Path, required=True)
    ap.add_argument("--review", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--report", type=Path, required=True)
    args = ap.parse_args()
    source = json.loads(args.source.read_text(encoding="utf-8"))
    review = json.loads(args.review.read_text(encoding="utf-8"))
    rows, report = adapt(source, review)
    for target, payload in ((args.out, rows), (args.report, report)):
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2)
                          + "\n", encoding="utf-8")
    print("FASTTRACK43_WORLD_DAYS_GOLD_SOURCE_ONLY",
          json.dumps({k: report[k] for k in (
              "sourceIds", "normalizedLocaleSlots", "candidateTranslatedLocaleSlots",
              "untranslatedFallbackSlots", "runtimePublished")}, sort_keys=True))


if __name__ == "__main__":
    main()
