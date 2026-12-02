#!/usr/bin/env python3
"""Source-bound, six-locale completeness ledger for the user's gold-standard day.

This NEVER writes historical stories, promotes a draft, or marks automatically
generated contextual copy as researched. It audits the generated app runtime
after Fast Track catalog admissions, producing independently checkable 100-ID
research batches. The same template can be displayed on every public day
without implying that all its fields have been source verified.
"""
from __future__ import annotations

from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / "assets" / "data"
SCOPE = ROOT / "data/editorial/reviews/curated428_final_scope_decisions_20261130.json"
REPORT = ROOT / "reports/story_template_coverage.json"
QUEUE = ROOT / "reports/story_template_research_waves.json"
LOCALES = ("en", "it", "es", "fr", "de", "pt")
CONTEXTUAL = "AI_CONTEXTUAL_SIX_LOCALE"


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def audit(catalog: dict, locale_docs: dict[str, dict], ledger: dict,
          excluded: list[str]) -> tuple[dict, dict]:
    records = catalog["records"]
    ids = {row["id"] for row in records}
    if len(ids) != len(records) or len(excluded) != len(set(excluded)):
        raise ValueError("duplicate canonical/scope IDs")
    if len(records) != 1005 or len(excluded) != 4 or not set(excluded) <= ids:
        raise ValueError("unexpected runtime count/scope")
    indexes = {}
    for locale in LOCALES:
        rows = locale_docs[locale]["entries"]
        index = {x["observanceId"]: x for x in rows}
        if len(index) != len(rows) or set(index) != ids:
            raise ValueError(f"{locale}: editorial IDs must exactly match canonical")
        indexes[locale] = index
    review_rows = ledger.get("records", [])
    ledger_by_id = {row["observanceId"]: row for row in review_rows}
    if len(ledger_by_id) != len(review_rows):
        raise ValueError("origin ledger has duplicate ID")
    # The origin ledger may predate additive Fast Track stages.
    if not set(ledger_by_id) <= ids:
        # Legacy source review index can describe a superset, but we only
        # inspect the current public identity and never count excluded records.
        ledger_by_id = {k: v for k, v in ledger_by_id.items() if k in ids}
    public_ids = ids - set(excluded)
    ready = Counter()
    by_locale = {locale: Counter() for locale in LOCALES}
    rows = []
    backlog = []
    for record in sorted(records, key=lambda x: x["id"]):
        rid = record["id"]
        if rid not in public_ids:
            continue
        row = ledger_by_id.get(rid, {})
        research = row.get("primaryResearch")
        verified_research = (
            row.get("originResearchStatus") == "PRIMARY_RESEARCHED_ORIGIN_IT_EN"
            and row.get("runtimeResearchPreviewAllowed") is True
            and isinstance(research, dict)
            and isinstance(research.get("locale"), dict)
            and bool(research.get("sourceUrls"))
        )
        research_locales = research["locale"] if verified_research else {}
        per_locale = {}
        six_locale_structured = bool(verified_research and
                                     set(LOCALES) <= set(row.get("sourceStructuredLocaleCodes", ["en", "it"])))
        if six_locale_structured:
            ready["allSixSourceLinkedHistory"] += 1
        for locale in LOCALES:
            entry = indexes[locale][rid]
            # Only locale fields explicitly admitted by the source-blob-pinned
            # origin ledger are evidence-backed. Merely present AI drafts
            # cannot silently qualify.
            source_locales = set(row.get("sourceStructuredLocaleCodes", ["en", "it"]))
            old = research_locales.get(locale) if locale in source_locales else None
            provenance = isinstance(old, dict)
            meaningful_origin = (
                provenance and bool(str(old.get("origin", "")).strip())
            ) or (
                entry["status"] != CONTEXTUAL and
                bool(str(entry.get("origin", "")).strip())
            )
            source_founder = provenance and bool(str(old.get("promoter", "")).strip())
            meaningful_purpose = (
                provenance and bool(str(old.get("purpose", "")).strip())
            ) or bool(str(entry.get("whyItMatters", "")).strip())
            source_facts = provenance and bool(old.get("facts"))
            authored_facts = (
                entry["status"] != CONTEXTUAL and
                bool(entry.get("quickFacts"))
            )
            source_specific_story = (
                entry["status"] != CONTEXTUAL and
                bool(str(entry.get("hook", "")).strip()) and
                bool(str(entry.get("summary", "")).strip())
            )
            actions = bool(entry.get("waysToTakePart"))
            full = all((
                meaningful_origin, source_founder, meaningful_purpose,
                source_facts or authored_facts, source_specific_story, actions,
            ))
            fields = {
                "originSpecific": bool(meaningful_origin),
                "founderSourceResearched": bool(source_founder),
                "purposeTextPresent": bool(meaningful_purpose),
                "individualFactsPresent": bool(source_facts or authored_facts),
                "originalLongStoryPresent": bool(source_specific_story),
                "participationSuggestionsPresent": bool(actions),
                "goldTemplateEditorialComplete": bool(full),
                "historyFallsBackToEnglish": bool(
                    locale not in ("en", "it") and verified_research
                    and not meaningful_origin
                ),
            }
            per_locale[locale] = fields
            for key, value in fields.items():
                if value:
                    by_locale[locale][key] += 1
        completed = all(x["goldTemplateEditorialComplete"] for x in per_locale.values())
        if completed:
            ready["allSix"] += 1
        else:
            missing = {
                loc: [field for field in (
                    "originSpecific", "founderSourceResearched",
                    "purposeTextPresent", "individualFactsPresent",
                    "originalLongStoryPresent", "participationSuggestionsPresent",
                ) if not flags[field]]
                for loc, flags in per_locale.items()
            }
            work_lane = ("EDITORIAL_FIELD_QA" if six_locale_structured
                         else "TRANSLATE_EXISTING_SOURCE_HISTORY" if verified_research
                         else "RESEARCH_NEW_SOURCE_HISTORY")
            backlog.append({
                "workLane": work_lane,
                "observanceId": rid,
                "canonicalTitleEn": record["canonicalTitleEn"],
                "sourceUrls": [s["url"] for s in record["sources"]],
                "authorityName": record["authority"]["name"],
                "introducedYearVerified": record.get("introducedYear"),
                "missingByLocale": missing,
                "admissionStatus": "SOURCE_RESEARCH_ONLY",
                "runtimeEditorialChanged": False,
            })
        rows.append({
            "observanceId": rid,
            "sourceUrls": [s["url"] for s in record["sources"]],
            "sourceResearchLedgerAvailable": bool(verified_research),
            "editorialCompleteAllSix": bool(completed),
            "locales": per_locale,
        })
    if len(rows) != 1001 or len(backlog) + ready["allSix"] != len(rows):
        raise ValueError("public catalog template audit not exhaustive")
    # Reuse 325 researched source stories before investigating missing origins.
    # This avoids paying the research cost twice; each wave is bounded to 100.
    lane_order = {"TRANSLATE_EXISTING_SOURCE_HISTORY": 0,
                  "EDITORIAL_FIELD_QA": 1,
                  "RESEARCH_NEW_SOURCE_HISTORY": 2}
    backlog.sort(key=lambda x: (lane_order[x["workLane"]], x["observanceId"]))
    batches = [
        {"batch": i // 100 + 1, "count": len(backlog[i:i + 100]),
         "workLanes": dict(Counter(x["workLane"] for x in backlog[i:i + 100])),
         "records": backlog[i:i + 100]}
        for i in range(0, len(backlog), 100)
    ]
    report = {
        "schemaVersion": 1,
        "mode": "WORLD_DAYS_GOLD_EXAMPLE_TEMPLATE_SOURCE_ONLY_GAP_AUDIT",
        "catalogVersion": catalog["datasetVersion"],
        "canonicalCount": len(records),
        "visibleCount": len(rows),
        "excludedIds": sorted(excluded),
        "locales": list(LOCALES),
        "allSixEditorialComplete": ready["allSix"],
        "allSixSourceLinkedHistoricalOrigins": ready["allSixSourceLinkedHistory"],
        "stillMissingSourceSpecificFields": len(backlog),
        "coverageByLocale": {loc: dict(by_locale[loc]) for loc in LOCALES},
        "records": rows,
        "noHistoricalFactsGenerated": True,
        "noHumanCertificationInferred": True,
        "noRuntimeOrEditorialMutation": True,
        "sourceUrlsNotLiveReverified": True,
    }
    worklist = {
        "schemaVersion": 1,
        "mode": "WORLD_DAYS_100_ID_WAVES_SOURCE_RESEARCH_ONLY",
        "catalogVersion": catalog["datasetVersion"],
        "totalResearchLeads": len(backlog),
        "workLanes": dict(Counter(x["workLane"] for x in backlog)),
        "prioritization": ["TRANSLATE_EXISTING_SOURCE_HISTORY",
                           "EDITORIAL_FIELD_QA", "RESEARCH_NEW_SOURCE_HISTORY"],
        "batchSize": 100,
        "batchCount": len(batches),
        "publicationAuthorized": False,
        "translationApproved": False,
        "batches": batches,
    }
    return report, worklist


def main() -> None:
    docs = {loc: load(ASSET / f"editorial_{loc}.json") for loc in LOCALES}
    scope = load(SCOPE)
    report, worklist = audit(
        load(ASSET / "official_core.json"),
        docs,
        load(ASSET / "origin_review_index.json"),
        scope["excludedFromUserVisibleCatalog"],
    )
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8")
    QUEUE.write_text(json.dumps(worklist, ensure_ascii=False, indent=2) + "\n",
                     encoding="utf-8")
    print("GOLD_EDITORIAL_TEMPLATE", json.dumps({
        "visible": report["visibleCount"],
        "allSixDeepComplete": report["allSixEditorialComplete"],
        "allSixSourceLinkedHistoricalOrigins": report["allSixSourceLinkedHistoricalOrigins"],
        "incomplete": report["stillMissingSourceSpecificFields"],
        "waves": worklist["batchCount"],
        "localeFounderSourceResearched": {
            lang: report["coverageByLocale"][lang].get("founderSourceResearched", 0)
            for lang in LOCALES
        },
    }, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
