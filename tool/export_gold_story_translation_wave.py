#!/usr/bin/env python3
"""Export the first 100 eligible source-researched gold stories for four-locale translation.

Existing EN/IT founder/history/facts are the immutable translation input.
No model inference, no fabricated dates and NO automatic runtime publication.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "assets/data"
REPORT = ROOT / "reports/story_template_research_waves.json"
OUT = ROOT / "reports/gold_story_existing_sources_translation_wave01.json"
SOURCE = ("en", "it")
TARGET = ("es", "fr", "de", "pt")
FIELDS = ("heading", "origin", "promoter", "purpose", "facts")


def digest(value: object) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def export(ledger: dict, queue: dict, core: dict, limit: int = 100) -> dict:
    by_id = {r["observanceId"]: r for r in ledger["records"]}
    records = {r["id"]: r for r in core["records"]}
    eligible = [
        candidate
        for batch in queue["batches"]
        for candidate in batch["records"]
        if candidate["workLane"] == "TRANSLATE_EXISTING_SOURCE_HISTORY"
    ]
    if len(eligible) != len({x["observanceId"] for x in eligible}):
        raise ValueError("duplicate research eligibility")
    if len(eligible) < limit or limit < 1:
        raise ValueError("not enough source-verified untranslated candidates")
    work = []
    for candidate in eligible[:limit]:
        rid = candidate["observanceId"]
        row = by_id[rid]
        if row.get("originResearchStatus") != "PRIMARY_RESEARCHED_ORIGIN_IT_EN":
            raise ValueError(f"{rid}: source research not admitted")
        if row.get("sourceStructuredLocaleCodes") != list(SOURCE):
            raise ValueError(f"{rid}: source already translated or not authorized")
        research = row["primaryResearch"]
        if not research or not research.get("sourceUrls"):
            raise ValueError(f"{rid}: missing research evidence")
        source = {
            lang: {field: research["locale"][lang][field] for field in FIELDS}
            for lang in SOURCE
        }
        for lang, content in source.items():
            if not all(content[field] for field in FIELDS):
                raise ValueError(f"{rid}: missing source field in {lang}")
        record = records[rid]
        provenance = {
            "id": rid,
            "sourceUrls": research["sourceUrls"],
            "reviewedAt": research["reviewedAt"],
            "introducedYear": research["introducedYear"],
            "firstObservedYear": research["firstObservedYear"],
            "source": source,
        }
        work.append({
            "observanceId": rid,
            "canonicalTitleEn": record["canonicalTitleEn"],
            "researchInputSha256": digest(provenance),
            "research": provenance,
            "targetLocales": list(TARGET),
            "neededFields": list(FIELDS),
            "translationStatus": "SOURCE_HISTORY_EN_IT_APPROVED_4_LOCALES_HOLD",
            "translationDrafts": {},
            "sourcePageLiveReverified": False,
            "publicationAuthorized": False,
            "humanCertified": False,
        })
    return {
        "schemaVersion": 1,
        "mode": "WORLD_DAYS_GOLD_STORY_SOURCE_PINNED_TRANSLATION_100",
        "sourceCatalogVersion": core["datasetVersion"],
        "wave": 1,
        "recordCount": len(work),
        "localeTasks": len(work) * len(TARGET),
        "sourceLocales": list(SOURCE),
        "targetLocales": list(TARGET),
        "publicationAuthorized": False,
        "humanCertified": False,
        "modelAlreadyExecuted": False,
        "historicalFactsGenerated": False,
        "records": work,
    }


def main() -> None:
    data = export(
        json.loads((ASSET / "origin_review_index.json").read_text(encoding="utf-8")),
        json.loads(REPORT.read_text(encoding="utf-8")),
        json.loads((ASSET / "official_core.json").read_text(encoding="utf-8")),
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("GOLD_STORY_TRANSLATION_QUEUE", json.dumps({
        "records": data["recordCount"], "tasks": data["localeTasks"],
        "modelExecuted": data["modelAlreadyExecuted"],
        "publicationAuthorized": data["publicationAuthorized"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
