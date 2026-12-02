#!/usr/bin/env python3
"""Fast Track 3: audited 5-ID WHO/UNESCO cohort -> generated consumer runtime.

A previously research-only dossier is NOT publication authority. A separate
explicit, SHA-pinned admission ledger plus exact-source QA is required.
Run after legacy 947-ID bulk importer, before content-pack construction.
This script does not invoke LLMs, send data to remote providers, or release an
APK/store build. It only changes generated build-time JSON.
"""
from __future__ import annotations

import argparse
from collections import Counter
import copy
from datetime import date
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from fasttrack_institutional_intake import day, normalized

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets/data"
MANIFEST = ROOT / "data/editorial/reviews/fasttrack3_institutional_5_admission_20261201.json"
RECEIPT = ROOT / "reports/fasttrack3_institutional_five/consumer_runtime_import.json"
LANGS = ("en", "it", "es", "fr", "de", "pt")
BEFORE = 949
COHORT = 5
TARGET = BEFORE + COHORT
STATUS = "AI_SOURCE_REVIEWED_SIX_LOCALE"
EXPECTED_IDS = frozenset({
    "world-hand-hygiene-day", "world-rabies-day", "world-polio-day",
    "world-leprosy-day",
    "international-day-against-violence-and-bullying-at-school-including-cyberbullying",
})
SOURCE_MODE = "SOURCE_RESEARCH_ONLY_NOT_FOR_AUTOMATIC_CATALOG_PUBLICATION"
ADMISSION_MODE = "WORLD_DAYS_FASTTRACK3_EXPLICIT_INSTITUTIONAL_ADMISSION"
ALLOWED_VISUALS = frozenset({
    "planet", "health", "people", "learning", "culture", "food", "future",
    "community",
})
ALLOWED_CATS = frozenset(x.upper() for x in ALLOWED_VISUALS)
SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-ZÀ-Þ])")
YEAR = re.compile(r"(?<!\d)(?:18|19|20)\d{2}(?!\d)")

# Voluntary, safe, original generic participation suggestions.
# The factual story itself comes unchanged from the six source-bound drafts.
ACTIONS = {
    "WHO": {
        "en": ["Read the WHO campaign information for the observance.",
               "Share reliable public-health information from trusted sources."],
        "it": ["Consulta le informazioni ufficiali della campagna dell'OMS.",
               "Condividi contenuti affidabili delle autorità sanitarie."],
        "es": ["Consulta la información oficial de la campaña de la OMS.",
               "Comparte recursos fiables de las autoridades sanitarias."],
        "fr": ["Consultez les informations officielles de la campagne de l'OMS.",
               "Partagez des ressources fiables des autorités sanitaires."],
        "de": ["Lesen Sie die offiziellen Informationen der WHO-Kampagne.",
               "Teilen Sie verlässliche Informationen von Gesundheitsbehörden."],
        "pt": ["Consulte as informações oficiais da campanha da OMS.",
               "Partilhe recursos fiáveis das autoridades de saúde."],
    },
    "UNESCO": {
        "en": ["Read UNESCO's resources about safe and inclusive schools.",
               "Discuss practical ways to prevent bullying in your community."],
        "it": ["Consulta le risorse UNESCO per una scuola sicura e inclusiva.",
               "Parla di come prevenire il bullismo nella tua comunità."],
        "es": ["Consulta los recursos de la UNESCO sobre escuelas seguras.",
               "Habla de cómo prevenir el acoso escolar en tu comunidad."],
        "fr": ["Consultez les ressources de l'UNESCO sur la sécurité à l'école.",
               "Échangez sur la prévention du harcèlement dans votre communauté."],
        "de": ["Lesen Sie UNESCO-Materialien über sichere und inklusive Schulen.",
               "Sprechen Sie darüber, wie sich Mobbing vor Ort vermeiden lässt."],
        "pt": ["Consulte os recursos da UNESCO sobre escolas seguras e inclusivas.",
               "Debata formas de prevenir o bullying na sua comunidade."],
    },
}


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False,
                               sort_keys=True) + "\n", encoding="utf-8")


def git_blob(path: Path) -> str:
    content = path.read_bytes()
    return hashlib.sha1(b"blob " + str(len(content)).encode() +
                        b"\x00" + content).hexdigest()


def source_review() -> tuple[dict, list[dict]]:
    manifest = read(MANIFEST)
    if (manifest.get("schemaVersion") != 1
            or manifest.get("mode") != ADMISSION_MODE
            or manifest.get("cohortId") != "who-unesco-five-20261201"
            or manifest.get("humanCertified") is not False
            or manifest.get("publicationStoreCertified") is not False
            or manifest.get("sourceReviewMethod") !=
            "APP_FACTORY_AI_PRIMARY_PAGE_AND_SIX_LOCALE_SOURCE_FACT_REVIEW"
            or manifest.get("sourceReviewDate") != "2026-12-01"
            or manifest.get("baselineContentPackVersion") != "2026.11.30.62.ia3.1"
            or manifest.get("targetContentPackVersion") != "2026.12.01.2"):
        raise ValueError("unapproved Fast Track 3 admission scope")
    source_file = Path(manifest.get("sourceFile", ""))
    if source_file.as_posix() != (
            "data/intake/fasttrack_institutional_five_source_verified_20261201.json"):
        raise ValueError("unexpected source archive; never import arbitrary files")
    source_path = ROOT / source_file
    if git_blob(source_path) != manifest.get("sourceGitBlobSha"):
        raise ValueError("institutional source snapshot changed since review")
    source = read(source_path)
    if (source.get("schemaVersion") != 1
            or source.get("mode") != SOURCE_MODE
            or source.get("publicationAuthorized") is not False
            or source.get("runtimeChanged") is not False
            or source.get("humanCertified") is not False
            or source.get("count") != COHORT
            or set(source.get("locales", [])) != set(LANGS)):
        raise ValueError("source archive must retain its research-only scope")
    records, decisions = source["records"], manifest.get("records")
    if not isinstance(decisions, list) or len(decisions) != COHORT:
        raise ValueError("five independent admission decisions required")
    if not isinstance(records, list) or len(records) != COHORT:
        raise ValueError("five pinned source records required")
    if ({r.get("id") for r in records} != EXPECTED_IDS or
            {r.get("id") for r in decisions} != EXPECTED_IDS):
        raise ValueError("unexpected or incomplete admission identities")
    if len({r["id"] for r in records}) != COHORT:
        raise ValueError("duplicate source ID")
    decision_by_id = {r["id"]: r for r in decisions}
    if len(decision_by_id) != COHORT:
        raise ValueError("duplicate admission decision")
    seen_names: set[str] = set()
    for row in records:
        rid = row["id"]
        decision = decision_by_id[rid]
        if (decision.get("decision") != "ADMIT_SOURCE_BOUND_SIX_LOCALE"
                or decision.get("qualifiedStatus") != STATUS
                or decision.get("manualExpertCertificate") is not False):
            raise ValueError(f"{rid}: missing independent admission review")
        if (row.get("identityReviewed") is not True
                or row.get("scope") != "GLOBAL"
                or row.get("country") is not None
                or row.get("sourceReviewedOn") != "2026-12-01"
                or row.get("editorialDraftStatus") !=
                "AI_AUTHORED_SIX_LOCALE_RESEARCH_DRAFT_QA_PENDING_NOT_PUBLISHED"):
            raise ValueError(f"{rid}: research/identity state drift")
        authority = row.get("authority", {})
        provider = authority.get("type")
        if provider not in ("WHO", "UNESCO"):
            raise ValueError(f"{rid}: unexpected authority")
        if (authority.get("officiality") != (
                "OFFICIAL_UNESCO" if provider == "UNESCO" else
                "RECOGNIZED_INSTITUTIONAL")):
            raise ValueError(f"{rid}: authority overstated")
        primary = row.get("attestations", [])
        if (len(primary) != 1 or
                primary[0].get("url") != decision.get("primarySourcePage") or
                primary[0].get("sourceClass") != "PRIMARY_ORIGINATOR"):
            raise ValueError(f"{rid}: source page is not the reviewed primary")
        host = urlsplit(primary[0]["url"]).hostname
        if host not in (("www.who.int",) if provider == "WHO"
                        else ("www.unesco.org",)):
            raise ValueError(f"{rid}: source host not owned by institution")
        rules = row.get("recurrenceRules")
        if not isinstance(rules, list) or len(rules) != 1:
            raise ValueError(f"{rid}: invalid recurrence cardinality")
        for year in (2026, 2027, 2028):
            if day(rules[0], year) != row["dateVectors"].get(str(year)):
                raise ValueError(f"{rid}: recurrence vector mismatch")
        if row.get("annualRuleEvidenceUrl") != primary[0]["url"]:
            raise ValueError(f"{rid}: recurrence unsupported by source")
        year = row.get("introducedYear")
        if provider == "UNESCO":
            if year != 2019 or not str(row.get("introducedYearSource", "")).startswith(
                    "https://www.unesco.org/"):
                raise ValueError("UNESCO 2019 institution year unverified")
        elif year is not None or row.get("introducedYearSource") is not None:
            raise ValueError(f"{rid}: unproven WHO establishment year")
        if (set(row.get("localizedTitles", {})) != set(LANGS)
                or row["localizedTitles"]["en"] != row["canonicalTitleEn"]
                or set(row.get("editorialDrafts", {})) != set(LANGS)
                or row["editorialOriginEn"] != row["editorialDrafts"]["en"]
                or not set(row.get("categories", [])) <= ALLOWED_CATS
                or row.get("visualKey") not in ALLOWED_VISUALS):
            raise ValueError(f"{rid}: multilingual metadata incomplete")
        if not row.get("categories"):
            raise ValueError(f"{rid}: missing categories")
        names = [row["canonicalTitleEn"], *row.get("aliases", [])]
        for name in names:
            key = normalized(name)
            if not key or key in seen_names:
                raise ValueError(f"{rid}: canonical/alias collision in cohort")
            seen_names.add(key)
        originals = row["editorialDrafts"]
        if len(set(text.casefold().strip() for text in originals.values())) != COHORT + 1:
            raise ValueError(f"{rid}: identical cross-locale language fallback")
        numbers = set(YEAR.findall(originals["en"]))
        for loc in LANGS:
            if (not row["localizedTitles"][loc].strip()
                    or not isinstance(originals[loc], str)
                    or len(originals[loc].strip()) < 120):
                raise ValueError(f"{rid}: incomplete {loc} narrative/title")
            if set(YEAR.findall(originals[loc])) != numbers:
                raise ValueError(f"{rid}: unsupported historical year in {loc}")
        if (rid == "world-leprosy-day" and rules[0].get("kind") != "LAST_WEEKDAY"):
            raise ValueError("leprosy day must be movable")
        if (provider == "UNESCO" and rules[0].get("kind") != "NTH_WEEKDAY"):
            raise ValueError("UNESCO day must be first Thursday of November")
    return manifest, sorted(records, key=lambda x: x["id"])


def article(row: dict, locale: str) -> dict:
    full = row["editorialDrafts"][locale].strip()
    parts = SENTENCE.split(full)
    summary = ""
    for item in parts:
        summary = (summary + " " + item).strip()
        if len(summary) >= 80:
            break
    remainder = full[len(summary):].strip()
    why = remainder if len(remainder) >= 75 else full
    provider = row["authority"]["type"]
    return {
        "observanceId": row["id"], "locale": locale,
        **({"translationOf": "en"} if locale != "en" else {}),
        "status": STATUS, "hook": "", "summary": summary,
        "whyThisDate": "", "origin": full, "whyItMatters": why,
        "quickFacts": [], "waysToTakePart": list(ACTIONS[provider][locale]),
        "relatedObservanceIds": [], "lastReviewedAt": "2026-12-01",
        "sourcePolicy": "Original source-bound editorial from institutional WHO/UNESCO pages; AI review, not human or historical certification.",
        "institutionalSourceUrls": [row["attestations"][0]["url"]],
        "aiEditorialProvenance": {
            "reviewLevel": "AI_SOURCE_BOUND_EDITORIAL_QA",
            "sourceResearchFile": MANIFEST.as_posix().replace(ROOT.as_posix() + "/", ""),
            "humanSignoff": False, "sourceClaimReviewDate": "2026-12-01",
            "modelGenerationThisBuild": False,
        },
    }


def canonical(row: dict) -> dict:
    authority = dict(row["authority"])
    authority["resolution"] = None
    original = row["attestations"][0]
    sources = [{"tier": "A_PRIMARY", "url": original["url"],
                "verifiedAt": row["sourceReviewedOn"]}]
    if row.get("introducedYearSource") and row["introducedYearSource"] != original["url"]:
        sources.append({"tier": "A_PRIMARY", "url": row["introducedYearSource"],
                        "verifiedAt": row["sourceReviewedOn"]})
    return {
        "id": row["id"], "canonicalTitleEn": row["canonicalTitleEn"],
        "aliases": row.get("aliases", []), "periodKind": "DAY",
        "recurrenceRules": row["recurrenceRules"], "scope": "GLOBAL",
        "countries": [], "regions": [], "authority": authority,
        "categories": row["categories"], "sources": sources,
        "visualKey": row["visualKey"], "editorialStatus": STATUS,
        "notes": [row.get("editorialNotes", "")],
        "lastVerifiedAt": row["sourceReviewedOn"],
        "localizedTitles": row["localizedTitles"],
        "introducedYear": row.get("introducedYear"),
        "introducedYearSource": row.get("introducedYearSource"),
    }


def index_entry(row: dict, canon: dict) -> dict:
    return {
        "observanceId": row["id"], "scope": "GLOBAL", "countries": [],
        "periodKind": "DAY", "authority": row["authority"]["name"],
        "officiality": row["authority"]["officiality"],
        "sourceTiers": [s["tier"] for s in canon["sources"]],
        "canonicalSourceUrls": [s["url"] for s in canon["sources"]],
        "introducedYear": row.get("introducedYear"),
        "originResearchStatus": "AI_SOURCE_BOUND_PRIMARY_PAGE_REVIEW",
        "editorialTranslationStatus": "AI_REVIEWED_SIX_LOCALE",
        "runtimeRichEditorialApproved": False,
        "runtimeResearchPreviewAllowed": True,
        "researchPreviewStatus": "AI_SOURCE_BOUND_SIX_LOCALE_NOT_HUMAN_CERTIFIED",
        "additionalTranslationDrafts": [],
        "primaryResearch": None,
    }


def transform(documents: dict, source_rows: list[dict],
              manifest: dict) -> tuple[dict, int]:
    """Side-effect-free, idempotent and all-or-nothing promotion."""
    docs = copy.deepcopy(documents)
    cat, occ, idx = (docs[x] for x in (
        "official_core.json", "occurrences_2026.json",
        "origin_review_index.json"))
    editions = {loc: docs[f"editorial_{loc}.json"] for loc in LANGS}
    new_ids = {row["id"] for row in source_rows}
    by_id = {x["id"]: x for x in cat["records"]}
    existing = new_ids & set(by_id)
    if existing and existing != new_ids:
        raise ValueError("partial prior cohort: no silent overwrite")
    if not existing:
        if (len(by_id) != BEFORE or cat.get("datasetVersion") !=
                manifest["baselineContentPackVersion"]):
            raise ValueError("baseline core count/version drift")
    else:
        if (len(by_id) != TARGET or cat.get("datasetVersion") !=
                manifest["targetContentPackVersion"]):
            raise ValueError("idempotent state must match exact target")
    current_names = {
        normalized(name) for r in cat["records"]
        if r["id"] not in new_ids
        for name in [r["canonicalTitleEn"], *r.get("aliases", [])]
    }
    for row in source_rows:
        if any(normalized(name) in current_names for name in (
                [row["canonicalTitleEn"], *row.get("aliases", [])])):
            raise ValueError(f"{row['id']}: canonical or alias already exists")
        if row["id"] in by_id and by_id[row["id"]] != canonical(row):
            raise ValueError(f"{row['id']}: immutable ID content conflict")
    for loc, doc in editions.items():
        by_locale = {r["observanceId"]: r for r in doc["entries"]}
        if len(by_locale) != len(doc["entries"]):
            raise ValueError(f"{loc}: duplicate existing editorial IDs")
        if len(by_locale) != (TARGET if existing else BEFORE):
            raise ValueError(f"{loc}: wrong pre-import catalog count")
        for row in source_rows:
            if row["id"] in by_locale and by_locale[row["id"]] != article(row, loc):
                raise ValueError(f"{loc}: existing approved story conflicts")
    if existing:
        return docs, 0
    if (len(occ["dateIndex"]) != 365 or
            len(idx.get("records", [])) != BEFORE):
        raise ValueError("date or source ledger baseline mismatch")
    old_occ = {o["observanceId"] for o in occ["occurrences"]}
    old_idx = {r["observanceId"] for r in idx["records"]}
    if new_ids & old_occ or new_ids & old_idx:
        raise ValueError("new IDs already indexed before import")
    for row in source_rows:
        canon = canonical(row)
        cat["records"].append(canon)
        idx["records"].append(index_entry(row, canon))
        day_2026 = row["dateVectors"]["2026"]
        occ["occurrences"].append({
            "observanceId": row["id"], "year": 2026,
            "startDate": day_2026, "endDate": day_2026,
            "derivedFromRule": True, "ruleIndex": 0,
        })
        matches = [day for day in occ["dateIndex"]
                   if day["date"] == day_2026]
        if len(matches) != 1:
            raise ValueError(f"{row['id']}: missing calendar index date")
        matches[0]["observanceIds"].append(row["id"])
        for loc, doc in editions.items():
            doc["entries"].append(article(row, loc))
    cat["records"].sort(key=lambda r: r["id"])
    cat["datasetVersion"] = manifest["targetContentPackVersion"]
    cat["coverage"] += " Five admitted, source-checked WHO/UNESCO global observances."
    occ["occurrences"].sort(key=lambda o: (o["startDate"], o["observanceId"]))
    occ["occurrenceCount"] = len(occ["occurrences"])
    for item in occ["dateIndex"]:
        item["observanceIds"] = sorted(set(item["observanceIds"]))
    idx["records"].sort(key=lambda r: r["observanceId"])
    idx["recordCount"] = idx["sourceCatalogCount"] = TARGET
    idx["datasetVersion"] = cat["datasetVersion"]
    counts = Counter(r["originResearchStatus"] for r in idx["records"])
    idx["originStatusCounts"] = dict(counts)
    idx["sourceTiersCount"] = dict(Counter(
        tier for rec in idx["records"] for tier in rec["sourceTiers"]))
    for loc, doc in editions.items():
        doc["entries"].sort(key=lambda item: item["observanceId"])
        doc["entryCount"] = len(doc["entries"])
        doc["datasetVersion"] = cat["datasetVersion"]
    return docs, COHORT


def execute(*, publish: bool) -> dict:
    manifest, rows = source_review()
    paths = ["official_core.json", "occurrences_2026.json",
             "origin_review_index.json"] + [f"editorial_{l}.json" for l in LANGS]
    original = {p: read(ASSETS / p) for p in paths}
    output, new = transform(original, rows, manifest)
    if any(len(output[f"editorial_{loc}.json"]["entries"]) != TARGET
           for loc in LANGS):
        raise ValueError("six-locale runtime not complete")
    if not publish:
        if new:
            raise ValueError("verify requires five IDs already imported")
        receipt = read(RECEIPT)
        if (receipt.get("integratedNew") != COHORT or
                receipt.get("contentPackVersion") !=
                manifest["targetContentPackVersion"] or
                receipt.get("newIds") != sorted(EXPECTED_IDS)):
            raise ValueError("missing exact-cohort runtime import receipt")
        return receipt
    if new != COHORT:
        raise ValueError("publishing duplicate input must be an explicit no-op")
    for name in paths:
        write(ASSETS / name, output[name])
    receipt = {
        "schemaVersion": 1,
        "mode": "FASTTRACK3_INSTITUTIONAL_RUNTIME_IMPORT_AFTER_APP_DOMAIN_QA",
        "contentPackVersion": manifest["targetContentPackVersion"],
        "sourceBlobShaVerified": manifest["sourceGitBlobSha"],
        "sourceReviewMode": manifest["sourceReviewMethod"],
        "sourceResearchArchiveStillHOLD": True,
        "previousRuntimeCount": BEFORE, "runtimeCountAfter": TARGET,
        "integratedNew": COHORT, "newIds": sorted(EXPECTED_IDS),
        "sixLocaleStories": COHORT * len(LANGS),
        "originIndexCount": len(output["origin_review_index.json"]["records"]),
        "dateIndexEntries": len(output["occurrences_2026.json"]["dateIndex"]),
        "appBuildFilesUpdated": paths,
        "humanSignoff": False, "storeReleased": False,
        "semanticModelActuallyUsedThisRun": False,
        "webPrimarySourceTruthCertifiedByCI": False,
    }
    write(RECEIPT, receipt)
    return receipt


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--publish", action="store_true")
    group.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    result = execute(publish=args.publish)
    print("FASTTRACK3_FIVE_REAL_RUNTIME", json.dumps({
        x: result[x] for x in (
            "previousRuntimeCount", "runtimeCountAfter", "integratedNew",
            "sixLocaleStories", "contentPackVersion")
    }, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
