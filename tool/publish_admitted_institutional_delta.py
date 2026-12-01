#!/usr/bin/env python3
"""World Days Fast Track 3: safe, additive, source-reviewed canonical admission.

Runs AFTER the original 947-record legacy validation and BEFORE content-pack
creation. Never rewrites old canonical IDs, stories or exclusions. The explicit
admission ledger is independent of the research-only intake input.
"""
from __future__ import annotations

import json
import hashlib
from collections import Counter
from copy import deepcopy
from pathlib import Path
from urllib.parse import urlsplit
from fasttrack_institutional_intake import day, normalized

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets/data"
SOURCE = ROOT / "data/intake/fasttrack_ia3_unesco_new_two_20261201.json"
DECISIONS = ROOT / "data/editorial/admissions/fasttrack_ia3_unesco_two_admission_20261201.json"
RECEIPT = ROOT / "reports/fasttrack_ia3_unesco_two_runtime_admission.json"
LANGS = ("en", "it", "es", "fr", "de", "pt")
BASE_COUNT = 947
EXCLUDED_COUNT = 4
STATUS = "AI_SOURCE_REVIEWED_SIX_LOCALE"
VERSION_SUFFIX = ".ia3.1"

# Original, low-risk language-specific calls to action. Not claims of medical
# benefit, official UNESCO campaign instructions or paid services.
ACTION = {
    "en": ["Read the UNESCO observance page.", "Explore a related language or cultural tradition."],
    "it": ["Leggi la pagina UNESCO dedicata alla giornata.", "Scopri una tradizione linguistica o culturale collegata."],
    "es": ["Lee la página de la UNESCO sobre esta jornada.", "Descubre una tradición lingüística o cultural relacionada."],
    "fr": ["Consulte la page de l'UNESCO consacrée à cette journée.", "Découvrez une tradition linguistique ou culturelle liée au thème."],
    "de": ["Lies die UNESCO-Seite zu diesem Gedenktag.", "Entdecke eine damit verbundene Sprache oder Kulturtradition."],
    "pt": ["Lê a página da UNESCO sobre esta data.", "Descobre uma tradição linguística ou cultural relacionada."],
}
WHY = {
    "en": "It highlights cultural continuity and the value of learning across communities.",
    "it": "Valorizza la continuità culturale e l'apprendimento tra comunità diverse.",
    "es": "Destaca la continuidad cultural y el valor del aprendizaje entre comunidades.",
    "fr": "Elle valorise la continuité culturelle et les échanges de connaissances entre communautés.",
    "de": "Er macht kulturelle Kontinuität und den Austausch von Wissen sichtbar.",
    "pt": "Valoriza a continuidade cultural e a partilha de conhecimento entre comunidades.",
}
FACT_PREFIX = {
    "en": ("Annual date:", "UNESCO designation:"),
    "it": ("Data annuale:", "Proclamazione UNESCO:"),
    "es": ("Fecha anual:", "Proclamación de la UNESCO:"),
    "fr": ("Date annuelle :", "Proclamation de l'UNESCO :"),
    "de": ("Jährliches Datum:", "UNESCO-Erklärung:"),
    "pt": ("Data anual:", "Proclamação da UNESCO:"),
}


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def put(path: Path, payload: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def plan(catalog: dict, source: dict, decisions: dict) -> list[dict]:
    if (source.get("schemaVersion") != 1
            or source.get("mode") != "SOURCE_RESEARCH_ONLY_NOT_FOR_AUTOMATIC_CATALOG_PUBLICATION"
            or source.get("publicationAuthorized") is not False
            or source.get("count") != len(source.get("records", []))):
        raise ValueError("untrusted or altered research input")
    if (decisions.get("schemaVersion") != 1
            or decisions.get("mode") != "WORLD_DAYS_FASTTRACK_IA3_EXPLICIT_ADMISSION_V1"
            or decisions.get("appCatalogAdmissionAuthorized") is not True
            or decisions.get("playReleaseAuthorized") is not False):
        raise ValueError("separate, explicit admission ledger missing")
    ids = decisions.get("acceptedIds")
    if (not isinstance(ids, list) or not 1 <= len(ids) <= 100
            or len(ids) != len(set(ids)) or source.get("count") != len(ids)):
        raise ValueError("admission ledger is not a disjoint research batch")
    if set(source.get("locales", [])) != set(LANGS):
        raise ValueError("unsupported locale set")
    source_ids = [r["id"] for r in source["records"]]
    if len(set(source_ids)) != len(source_ids) or set(source_ids) != set(ids):
        raise ValueError("identity not admitted by ledger")

    existing_ids = {row["id"] for row in catalog["records"]}
    existing_names = {
        normalized(name)
        for row in catalog["records"]
        for name in [row["canonicalTitleEn"], *row.get("aliases", []),
                     *row.get("localizedTitles", {}).values()]
        if normalized(name)
    }
    admitted_names = set()
    rows = []
    for rid in sorted(ids):
        record = next(x for x in source["records"] if x["id"] == rid)
        if rid in existing_ids:
            raise ValueError("duplicate canonical ID: " + rid)
        names = [record["canonicalTitleEn"], *record.get("aliases", []),
                 *record["localizedTitles"].values()]
        name_keys = {normalized(x) for x in names}
        if ("" in name_keys or name_keys & existing_names or name_keys & admitted_names):
            raise ValueError("canonical or semantic title collision: " + rid)
        admitted_names.update(name_keys)
        if set(record["localizedTitles"]) != set(LANGS) or set(record["editorialDrafts"]) != set(LANGS):
            raise ValueError("missing localized content: " + rid)
        if (record["localizedTitles"]["en"] != record["canonicalTitleEn"]
                or record["editorialDrafts"]["en"] != record["editorialOriginEn"]):
            raise ValueError("English master drift: " + rid)
        if any(len(s.strip()) < 120 for s in record["editorialDrafts"].values()):
            raise ValueError("incomplete six-locale story: " + rid)
        if (record["scope"] != "GLOBAL" or record["country"] is not None
                or record["authority"]["type"] != "UNESCO"
                or record["authority"]["officiality"] != "OFFICIAL_UNESCO"
                or record["introducedYear"] != 2025):
            raise ValueError("incorrect institutional classification: " + rid)
        urls = [x["url"] for x in record["attestations"]]
        if (not urls or record["introducedYearSource"] not in urls
                or record["identityEvidenceUrl"] not in urls):
            raise ValueError("source URL missing from attestations: " + rid)
        if any(urlsplit(u).scheme != "https" or urlsplit(u).hostname != "www.unesco.org"
               for u in urls):
            raise ValueError("source domain is not canonical UNESCO: " + rid)
        rule, = record["recurrenceRules"]
        if rule.get("kind") != "FIXED_DATE":
            raise ValueError("unsupported yearly rule: " + rid)
        expected = {str(y): day(rule, y) for y in (2026, 2027, 2028)}
        if expected != record["dateVectors"]:
            raise ValueError("date rule conflict: " + rid)
        if record.get("sourceReviewedOn") != decisions.get("sourceReviewedOn"):
            raise ValueError("source review checkpoint mismatch: " + rid)
        if record.get("editorialDraftStatus") != "DRAFT_QA_PENDING_NOT_PUBLISHED":
            raise ValueError("research status has been modified: " + rid)
        rows.append(record)
    return rows


def apply(catalog: dict, occurrence: dict, editorials: dict, origin: dict,
          source: dict, decisions: dict) -> tuple[dict, dict, dict, dict, dict]:
    """Pure-copy staging before writes: a failed gate cannot partially mutate."""
    catalog, occurrence, editorials, origin = deepcopy(
        (catalog, occurrence, editorials, origin))
    existing_count = len(catalog["records"])
    if existing_count != BASE_COUNT:
        raise ValueError("legacy base must be exactly 947 records")
    if origin["recordCount"] != BASE_COUNT or len(origin["records"]) != BASE_COUNT:
        raise ValueError("origin ledger not aligned to source baseline")
    if any(doc["entryCount"] != BASE_COUNT or len(doc["entries"]) != BASE_COUNT
           for doc in editorials.values()):
        raise ValueError("six locale base not aligned to source baseline")
    rows = plan(catalog, source, decisions)
    old_ids = {x["id"] for x in catalog["records"]}
    original_locale_ids = {
        lang: [x["observanceId"] for x in editorials[lang]["entries"]]
        for lang in LANGS
    }
    if any(set(ids) != old_ids for ids in original_locale_ids.values()):
        raise ValueError("base locale parity broken")
    origin_ids = {x["observanceId"] for x in origin["records"]}
    if origin_ids != old_ids:
        raise ValueError("base origin parity broken")
    for x in rows:
        rid = x["id"]
        urls = [att["url"] for att in x["attestations"]]
        new_record = {
            "id": rid, "canonicalTitleEn": x["canonicalTitleEn"],
            "aliases": x.get("aliases", []), "periodKind": "DAY",
            "recurrenceRules": x["recurrenceRules"], "scope": "GLOBAL",
            "countries": [], "regions": [], "authority": {
                **x["authority"], "resolution": None},
            "sources": [{"tier": "A_PRIMARY", "url": url,
                         "verifiedAt": x["sourceReviewedOn"]} for url in urls],
            "categories": x["categories"], "visualKey": x["visualKey"],
            "localizedTitles": x["localizedTitles"],
            "editorialStatus": STATUS, "introducedYear": x["introducedYear"],
            "introducedYearSource": x["introducedYearSource"],
            "lastVerifiedAt": x["sourceReviewedOn"],
            "notes": ["Primary UNESCO observance. Six original AI editorial locales; "
                      "not a professional or human certification."],
        }
        catalog["records"].append(new_record)
        start = x["dateVectors"]["2026"]
        occurrence["occurrences"].append({
            "observanceId": rid, "year": 2026,
            "startDate": start, "endDate": start,
            "derivedFromRule": True, "ruleIndex": 0,
        })
        matches = [z for z in occurrence["dateIndex"] if z["date"] == start]
        if len(matches) != 1:
            raise ValueError("generated 2026 date index incomplete: " + rid)
        matches[0]["observanceIds"] = sorted(set(matches[0]["observanceIds"] + [rid]))

        for lang in LANGS:
            title = x["localizedTitles"][lang]
            text = x["editorialDrafts"][lang].strip()
            entry = {
                "observanceId": rid, "locale": lang, "status": STATUS,
                "translationOf": "en" if lang != "en" else None,
                "hook": title, "summary": text.split(". ", 1)[0].strip(),
                "whyThisDate": f"{FACT_PREFIX[lang][0]} {start[5:]}",
                "origin": text, "whyItMatters": WHY[lang],
                "quickFacts": [
                    f"{FACT_PREFIX[lang][0]} {start[5:]}",
                    f"{FACT_PREFIX[lang][1]} {x['introducedYear']}",
                ],
                "waysToTakePart": ACTION[lang],
                "relatedObservanceIds": [],
                "lastReviewedAt": x["sourceReviewedOn"],
                "sourcePolicy": "Primary UNESCO source: " + urls[0] +
                    "; AI editorial translation validated structurally and "
                    "reviewed for consistency, not a human-certified text.",
            }
            editorials[lang]["entries"].append(entry)

        origin["records"].append({
            "observanceId": rid, "scope": "GLOBAL", "countries": [],
            "periodKind": "DAY", "authority": "UNESCO",
            "officiality": "OFFICIAL_UNESCO", "sourceTiers": ["A_PRIMARY"] * len(urls),
            "canonicalSourceUrls": urls, "introducedYear": 2025,
            "originResearchStatus": "SOURCE_REVIEWED_INSTITUTIONAL_AI_SIX_LOCALE",
            "editorialTranslationStatus": STATUS,
            "runtimeRichEditorialApproved": True, "runtimeResearchPreviewAllowed": False,
            "researchPreviewStatus": None, "additionalTranslationDrafts": [],
            "primaryResearch": None,
        })

    count = BASE_COUNT + len(rows)
    catalog["records"].sort(key=lambda row: row["id"])
    occurrence["occurrences"].sort(key=lambda row: (row["startDate"], row["observanceId"]))
    occurrence["occurrenceCount"] = len(occurrence["occurrences"])
    for lang in LANGS:
        # Keep the existing 947 members and their order unchanged.
        editorials[lang]["entryCount"] = len(editorials[lang]["entries"])
        if editorials[lang]["entryCount"] != count:
            raise ValueError("locale append lost records")
        assert original_locale_ids[lang] == [
            x["observanceId"] for x in editorials[lang]["entries"][:BASE_COUNT]]
    base_version = catalog["datasetVersion"]
    if base_version.endswith(VERSION_SUFFIX):
        raise ValueError("only a fresh 947-record legacy base may be updated")
    version = base_version + VERSION_SUFFIX
    catalog["datasetVersion"] = version
    origin["datasetVersion"] = version
    origin["recordCount"] = origin["sourceCatalogCount"] = count
    sts = Counter(x["originResearchStatus"] for x in origin["records"])
    origin["originStatusCounts"] = dict(sts)
    origin["sourceTiersCount"] = dict(Counter(
        t for x in origin["records"] for t in x["sourceTiers"]))
    # The historic 'rich origin' count is not conflated with new AI six-locale stories.
    origin["reviewedRichOriginCount"] = sts["PRIMARY_RESEARCHED_ORIGIN_IT_EN"]
    if {r["id"] for r in catalog["records"]} != {
            z["observanceId"] for z in origin["records"]}:
        raise ValueError("canonical provenance mismatch")
    if len({r["id"] for r in catalog["records"]}) != count:
        raise ValueError("duplicate IDs after append")
    if len({x["observanceId"] for x in occurrence["occurrences"]
            if x["observanceId"] in {r["id"] for r in rows}}) != len(rows):
        raise ValueError("missing new 2026 occurrences")
    receipt = {
        "schemaVersion": 1, "mode": "FASTTRACK_IA3_EXPLICIT_INSTITUTIONAL_ADMISSION",
        "legacyCanonicalCountPreserved": BASE_COUNT, "newAdmitted": len(rows),
        "baseConsumerCatalogCount": count,
        "visibleAfterScopeExclusion": count - EXCLUDED_COUNT,
        "newIds": [r["id"] for r in rows],
        "excludedHistoricalCountUnchanged": EXCLUDED_COUNT,
        "datasetVersion": version, "humanCertified": False,
        "sourcePageIndependentlyFetchedByScript": False,
        "sourceApproval": decisions["mode"],
        "physicalAndroidCertified": False, "storePublished": False,
    }
    return catalog, occurrence, editorials, origin, receipt



def fingerprint(payload: dict) -> str:
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False,
                     separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def verify_replay(catalog: dict, occurrence: dict, editorials: dict, origin: dict,
                  source: dict, decisions: dict, receipt: dict) -> dict:
    """Strong no-op: identical source/decision hashes, IDs, dates and six locales."""
    ids = decisions["acceptedIds"]
    expected = BASE_COUNT + len(ids)
    if (len(catalog["records"]) != expected
            or not catalog["datasetVersion"].endswith(VERSION_SUFFIX)
            or receipt.get("datasetVersion") != catalog["datasetVersion"]
            or receipt.get("newAdmitted") != len(ids)
            or set(receipt.get("newIds", [])) != set(ids)
            or receipt.get("researchSha256") != fingerprint(source)
            or receipt.get("admissionSha256") != fingerprint(decisions)
            or origin.get("recordCount") != expected
            or origin.get("datasetVersion") != catalog["datasetVersion"]):
        raise ValueError("non-idempotent admission replay: fingerprint/count drift")
    cat_ids = [r["id"] for r in catalog["records"]]
    if len(set(cat_ids)) != expected or not set(ids) <= set(cat_ids):
        raise ValueError("non-idempotent admission replay: canonical drift")
    if len({r["observanceId"] for r in origin["records"]}) != expected:
        raise ValueError("non-idempotent admission replay: provenance drift")
    for lang in LANGS:
        entries = editorials[lang]["entries"]
        if len(entries) != expected or editorials[lang]["entryCount"] != expected:
            raise ValueError("non-idempotent admission replay: locale count drift")
        matched = {e["observanceId"]: e for e in entries if e["observanceId"] in ids}
        if len(matched) != len(ids) or any(
                matched[rid]["origin"] != next(row["editorialDrafts"][lang]
                    for row in source["records"] if row["id"] == rid)
                for rid in ids):
            raise ValueError("non-idempotent admission replay: text drift")
    for row in source["records"]:
        rid = row["id"]
        if sum(o["observanceId"] == rid and o["startDate"] == row["dateVectors"]["2026"]
               for o in occurrence["occurrences"]) != 1:
            raise ValueError("non-idempotent admission replay: date drift")
    return receipt


def run() -> dict:
    src, ledger = read(SOURCE), read(DECISIONS)
    paths = {
        "catalog": ASSETS / "official_core.json",
        "occ": ASSETS / "occurrences_2026.json",
        "origin": ASSETS / "origin_review_index.json",
        **{lang: ASSETS / f"editorial_{lang}.json" for lang in LANGS},
    }
    cat = read(paths["catalog"])
    if len(cat["records"]) != BASE_COUNT:
        if not RECEIPT.exists():
            raise ValueError("admission replay has no receipt")
        receipt = verify_replay(
            cat, read(paths["occ"]),
            {lang: read(paths[lang]) for lang in LANGS},
            read(paths["origin"]), src, ledger, read(RECEIPT))
        print("FASTTRACK_IA3_IDEMPOTENT_NOOP", json.dumps(receipt, sort_keys=True))
        return receipt
    new_cat, new_occ, new_ed, new_origin, report = apply(
        cat, read(paths["occ"]), {lang: read(paths[lang]) for lang in LANGS},
        read(paths["origin"]), src, ledger,
    )
    # All gates run before any output is written; generated build outputs
    # are reconstructable on failure, and are not user-owned persisted state.
    put(paths["catalog"], new_cat)
    put(paths["occ"], new_occ)
    for lang in LANGS:
        put(paths[lang], new_ed[lang])
    put(paths["origin"], new_origin)
    report["researchSha256"] = fingerprint(src)
    report["admissionSha256"] = fingerprint(ledger)
    put(RECEIPT, report)
    print("FASTTRACK_IA3_INSTITUTIONAL_ADMISSION", json.dumps(report, sort_keys=True))
    return report


if __name__ == "__main__":
    run()
