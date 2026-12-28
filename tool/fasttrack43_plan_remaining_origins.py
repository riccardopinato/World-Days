#!/usr/bin/env python3
"""Fast Track 4.3: prepare NEXT disjoint source-researched history batches.

The first 100-ID history cohort was already started in PR #275; this tool
does not reprocess it. It partitions the remaining previously researched EN/IT
histories into 100-ID cohorts, preserving identity/source/date/fact fingerprints.
No model execution or publishing is performed.
"""
from __future__ import annotations

import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tool.export_gold_story_translation_wave import FIELDS, SOURCE, TARGET, digest

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/gold_history_future_source_waves"
MAIN_SHA = "0f343468d99d5f37f8741d9ee839d82189922769"


def prepare(ledger: dict, queue: dict, core: dict, existing_wave01: dict):
    identities = {r["observanceId"]: r for r in ledger["records"]}
    records = {r["id"]: r for r in core["records"]}
    eligible = [
        item["observanceId"] for batch in queue["batches"]
        for item in batch["records"]
        if item["workLane"] == "TRANSLATE_EXISTING_SOURCE_HISTORY"
    ]
    if len(eligible) != len(set(eligible)):
        raise ValueError("DUPLICATE_TRANSLATION_SOURCE_ID")
    first = [x["observanceId"] for x in existing_wave01["records"]]
    if (existing_wave01.get("recordCount") != 100
            or existing_wave01.get("publicationAuthorized") is not False
            or first != eligible[:100]):
        raise ValueError("FIRST_100_SOURCE_WAVE_CHANGED")
    if len(eligible) < 101:
        raise ValueError("NO_FURTHER_BILINGUAL_SOURCES")
    rest = eligible[100:]
    batches = []
    for offset in range(0, len(rest), 100):
        batch_ids = rest[offset:offset+100]
        wave = offset//100 + 2
        material = []
        for rid in batch_ids:
            if rid not in identities or rid not in records:
                raise ValueError("MISSING_CANONICAL_ID:" + rid)
            row = identities[rid]
            if (row.get("originResearchStatus") != "PRIMARY_RESEARCHED_ORIGIN_IT_EN"
                    or row.get("sourceStructuredLocaleCodes") != list(SOURCE)):
                raise ValueError("NO_APPROVED_BILINGUAL_SOURCE:" + rid)
            research = row.get("primaryResearch")
            if not isinstance(research, dict) or not research.get("sourceUrls"):
                raise ValueError("MISSING_ORIGIN_RESEARCH:" + rid)
            locale = research.get("locale", {})
            if set(SOURCE) - set(locale):
                raise ValueError("MISSING_BILINGUAL_ORIGINAL:" + rid)
            texts = {
                lang: {field: locale[lang][field] for field in FIELDS}
                for lang in SOURCE
            }
            if any(not texts[lang][field] for lang in SOURCE for field in FIELDS):
                raise ValueError("EMPTY_ORIGINAL_FIELD:" + rid)
            provenance = {
                "id": rid, "sourceUrls": research["sourceUrls"],
                "reviewedAt": research["reviewedAt"],
                "introducedYear": research["introducedYear"],
                "firstObservedYear": research["firstObservedYear"],
                "source": texts,
            }
            material.append({
                "observanceId": rid,
                "canonicalTitleEn": records[rid]["canonicalTitleEn"],
                "researchInputSha256": digest(provenance),
                "research": provenance,
                "targetLocales": list(TARGET),
                "neededFields": list(FIELDS),
                "translationStatus": "SOURCE_HISTORY_EN_IT_APPROVED_4_LOCALES_HOLD",
                "translationDrafts": {},
                "publicationAuthorized": False,
                "humanCertified": False,
                "sourcePageLiveReverified": False,
            })
        batches.append({
            "schemaVersion": 1,
            "mode": "WORLD_DAYS_GOLD_HISTORY_NEXT_SOURCE_ONLY_BATCH",
            "sourceMainSha": MAIN_SHA,
            "sourceCatalogVersion": core["datasetVersion"],
            "wave": wave,
            "recordCount": len(material),
            "localeTasks": 4*len(material),
            "sourceLocales": list(SOURCE),
            "targetLocales": list(TARGET),
            "modelExecuted": False,
            "publicationAuthorized": False,
            "records": material,
        })
    planned = [r["observanceId"] for batch in batches for r in batch["records"]]
    if len(set(planned)) != len(rest) or set(planned) & set(first):
        raise ValueError("CROSS_WAVE_SOURCE_ID_DUPLICATE")
    manifest = {
        "schemaVersion": 1, "mode": "FASTTRACK43_GOLD_HISTORY_FUTURE_SOURCE_PLAN",
        "sourceMainSha": MAIN_SHA, "catalogVersion": core["datasetVersion"],
        "totalPreviouslyResearchedBilingualBacklog": len(eligible),
        "wave01SourceIDsAlreadyInProgress": 100,
        "remainingUntranslatedSourceIDs": len(rest),
        "remainingLocaleTasks": 4*len(rest),
        "futureBatches": [
            {"wave": b["wave"], "recordCount": b["recordCount"],
             "localeTasks": b["localeTasks"],
             "sourceIDs": [x["observanceId"] for x in b["records"]]}
            for b in batches
        ],
        "modelExecuted": False,
        "publicationAuthorized": False,
        "runtimePublished": False,
        "humanCertified": False,
    }
    return batches, manifest


def main():
    source = lambda path: json.loads((ROOT/path).read_text(encoding="utf-8"))
    packs, manifest = prepare(
        source("assets/data/origin_review_index.json"),
        source("reports/story_template_research_waves.json"),
        source("assets/data/official_core.json"),
        source("reports/gold_story_existing_sources_translation_wave01.json"),
    )
    OUT.mkdir(parents=True, exist_ok=True)
    for batch in packs:
        path = OUT/f"gold_source_wave{batch['wave']:02}.json"
        path.write_text(json.dumps(batch,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (OUT/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",
                                     encoding="utf-8")
    print("FASTTRACK43_GOLD_NEXT_SOURCE_WAVES",json.dumps({
        "sourceIds":manifest["remainingUntranslatedSourceIDs"],
        "translationTasks":manifest["remainingLocaleTasks"],
        "batches":[b["recordCount"] for b in packs],
        "modelExecuted":False,"publicationAuthorized":False,
    },sort_keys=True))


if __name__ == "__main__":
    main()
