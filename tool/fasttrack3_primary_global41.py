#!/usr/bin/env python3
"""Fast Track 3: 41 new originator-first-party global campaigns admitted atomically.

Source-first NGO observances are NOT UN/WHO/UNESCO proclamations. Rebuild legacy 947, two UNESCO, five WHO/UNESCO and ten NGO campaigns first.
No network, OpenAI paid APIs, app release or human certification.
"""
from __future__ import annotations

import argparse
from collections import Counter
import copy
from datetime import date
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

from fasttrack_institutional_intake import day, normalized

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets/data"
MANIFEST = ROOT / "data/editorial/admissions/fasttrack3_primary_global41_admission_20261201.json"
RECEIPT = ROOT / "reports/fasttrack3_primary_global41_runtime.json"
LANGS = ("en", "it", "es", "fr", "de", "pt")
BEFORE = 964
COUNT = 41
TARGET = 1005
EXCLUDED = 4
STATUS = "AI_SOURCE_REVIEWED_SIX_LOCALE"

ACTIONS = {
 "en": ["Read the campaign organizer's own information.", "Explore a related topic using reliable sources."],
 "it": ["Consulta le informazioni dell'ente promotore.", "Approfondisci il tema attraverso fonti affidabili."],
 "es": ["Consulta la información de la entidad promotora.", "Explora el tema mediante fuentes fiables."],
 "fr": ["Consultez les informations de l'organisme promoteur.", "Approfondissez le sujet grâce à des sources fiables."],
 "de": ["Lies die Informationen der Trägerorganisation.", "Informiere dich anhand verlässlicher Quellen über das Thema."],
 "pt": ["Consulta as informações da entidade promotora.", "Explora o tema através de fontes fiáveis."],
}

WHY_DATE={
    "en":"The annual date is set by the campaign originator, not by the UN.",
    "it":"La data annuale è stabilita dall'ente promotore, non dalle Nazioni Unite.",
    "es":"La fecha anual procede de la entidad promotora, no de las Naciones Unidas.",
    "fr":"La date annuelle dépend de l'organisme promoteur, et non des Nations unies.",
    "de":"Das jährliche Datum stammt von der Trägerorganisation, nicht von der UNO.",
    "pt":"A data anual é definida pela entidade promotora, não pelas Nações Unidas.",
}

def load(p):
    return json.loads(p.read_text(encoding="utf-8"))

def write(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")

def git_blob(p):
    data = p.read_bytes()
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def validate_source(source, ledger):
    if (ledger.get("schemaVersion") != 1
        or ledger.get("mode") != "WORLD_DAYS_FASTTRACK3_PRIMARY_GLOBAL41_ADMISSION"
        or ledger.get("humanCertified") is not False
        or ledger.get("publicationStoreCertified") is not False
        or ledger.get("publicationWebDeployed") is not False
        or ledger.get("baselineContentPackVersion") != "2026.12.01.3"
        or ledger.get("targetContentPackVersion") != "2026.12.01.4"
        or ledger.get("sourceReviewedOn") != "2026-12-01"):
        raise ValueError("unapproved source admission scope")
    path = ROOT / ledger["sourceFile"]
    if path != ROOT / "data/intake/fasttrack3_primary_global41_20261201.json":
        raise ValueError("untrusted source path")
    if git_blob(path) != ledger["sourceGitBlobSha"]:
        raise ValueError("reviewed primary source blob changed")
    if (source.get("schemaVersion") != 1
        or source.get("mode") != "SOURCE_RESEARCH_ONLY_NOT_FOR_AUTOMATIC_CATALOG_PUBLICATION"
        or source.get("publicationAuthorized") is not False
        or source.get("runtimeChanged") is not False
        or source.get("humanCertified") is not False
        or source.get("count") != 41
        or len(source.get("records", [])) != 41
        or set(source.get("locales", [])) != set(LANGS)):
        raise ValueError("source archive drifted or attempted self-publication")
    accepted, held = ledger["acceptedIds"], ledger["heldIds"]
    if (len(accepted) != COUNT or len(set(accepted)) != COUNT
        or held != []
        or set(accepted) & set(held)
        or set(accepted) | set(held) != {r["id"] for r in source["records"]}):
        raise ValueError("admitted/held identity partition mismatch")
    seen=set()
    rows=[]
    for row in source["records"]:
        rid=row["id"]
        if rid not in accepted:
            continue
        if row.get("publicationAuthorized") is not False:
            raise ValueError(f"{rid}: research attempted to authorize itself")
        if (row["scope"] != "GLOBAL" or row["country"] is not None
            or row["sourceReviewedOn"] != "2026-12-01"
            or row.get("editorialStatus") != "SOURCE_RESEARCH_ONLY"):
            raise ValueError(f"{rid}: research identity drift")
        authority=row["authority"]
        if (authority["officiality"] not in ("RECOGNIZED_NGO", "RECOGNIZED_INSTITUTIONAL")
            or authority["type"] not in ("NGO", "INSTITUTIONAL")):
            raise ValueError(f"{rid}: officiality falsely claimed")
        url=urlsplit(row["sourceUrl"])
        if (url.scheme != "https" or not url.hostname
            or url.hostname != row["primaryOriginatorHost"]
            or (url.path in ("", "/") and url.geturl() != "https://gaad.foundation/")):
            raise ValueError(f"{rid}: originator URL invalid")
        rules=row["recurrenceRules"]
        if len(rules) != 1 or rules[0]["kind"] not in ("FIXED_DATE", "NTH_WEEKDAY", "LAST_WEEKDAY"):
            raise ValueError(f"{rid}: recurrence unsupported")
        expected={str(y): day(rules[0],y) for y in (2026,2027,2028)}
        if row["dateVectors"] != expected:
            raise ValueError(f"{rid}: 2026-28 annual vectors wrong")
        if row["introducedYear"] is not None and (
            not 1900 <= row["introducedYear"] <= 2026
            or urlsplit(row["introducedYearSource"]).hostname != url.hostname):
            raise ValueError(f"{rid}: origin year unsourced")
        names=row["localizedTitles"]
        stories=row["editorialDrafts"]
        if (set(names) != set(LANGS) or set(stories) != set(LANGS)
            or names["en"] != row["canonicalTitleEn"]
            or stories["en"] != row["editorialOriginEn"]
            or not row["categories"] or row["visualKey"] not in (
                 "planet","health","people","learning","culture","food","future","community")):
            raise ValueError(f"{rid}: incomplete localized source record")
        if (any(len(t) < 165 for t in stories.values())
            or len(set(v.casefold() for v in stories.values())) != len(LANGS)):
            raise ValueError(f"{rid}: untranslated or too-short AI copy")
        for title in [row["canonicalTitleEn"], *row["aliases"], *names.values()]:
            key=normalized(title)
            if not key:
                raise ValueError(f"{rid}: empty title")
            # The same locale's spelling may equal the English canonical title.
            if key in seen and key != normalized(row["canonicalTitleEn"]):
                raise ValueError(f"{rid}: cross-campaign title collision")
            seen.add(key)
        rows.append(row)
    if len(rows) != COUNT:
        raise ValueError("approved scope not fully represented")
    return sorted(rows, key=lambda x:x["id"])

def article(row, lang):
    text=row["editorialDrafts"][lang]
    return {
        "observanceId":row["id"], "locale":lang,
        **({"translationOf":"en"} if lang != "en" else {}),
        "status":STATUS, "hook":row["localizedTitles"][lang],
        "summary":text.split(". ",1)[0].strip(),
        "whyThisDate":WHY_DATE[lang],
        "origin":text, "whyItMatters":text, "quickFacts":[],
        "waysToTakePart":ACTIONS[lang], "relatedObservanceIds":[],
        "lastReviewedAt":"2026-12-01",
        "sourcePolicy":"First-party originator campaign evidence; non-UN initiative, AI translation QA, no human expert certificate.",
        "aiEditorialProvenance":{"reviewLevel":"AI_ORIGINATOR_SOURCE_BOUND_EDITORIAL_QA",
            "sourceResearchFile":"data/intake/fasttrack3_primary_global41_20261201.json",
            "humanSignoff":False, "modelGenerationThisBuild":False}
    }

def canonical(row):
    sources=[{"tier":"D_ORIGINATOR","url":row["sourceUrl"],"verifiedAt":"2026-12-01"}]
    if row["introducedYearSource"] and row["introducedYearSource"] != row["sourceUrl"]:
        sources.append({"tier":"D_ORIGINATOR","url":row["introducedYearSource"],
                        "verifiedAt":"2026-12-01"})
    return {
        "id":row["id"],"canonicalTitleEn":row["canonicalTitleEn"],"aliases":row["aliases"],
        "periodKind":"DAY","recurrenceRules":row["recurrenceRules"],"scope":"GLOBAL",
        "countries":[],"regions":[],
        "authority":{**row["authority"],"resolution":None},
        "sources":sources,
        "categories":row["categories"],"visualKey":row["visualKey"],
        "localizedTitles":row["localizedTitles"],
        "editorialStatus":STATUS,"lastVerifiedAt":"2026-12-01",
        "introducedYear":row["introducedYear"],
        "introducedYearSource":row["introducedYearSource"],
        "notes":["Originator-run awareness campaign, not an official UN designation."]
    }

def origin(row):
    return {
        "observanceId":row["id"],"scope":"GLOBAL","countries":[],
        "periodKind":"DAY","authority":row["authority"]["name"],
        "officiality":row["authority"]["officiality"],
        "sourceTiers":["D_ORIGINATOR"]*len(canonical(row)["sources"]),
        "canonicalSourceUrls":[s["url"] for s in canonical(row)["sources"]],
        "introducedYear":row["introducedYear"],
        "originResearchStatus":"AI_SOURCE_BOUND_ORIGINATOR_CAMPAIGN",
        "editorialTranslationStatus":"AI_REVIEWED_SIX_LOCALE",
        "runtimeRichEditorialApproved":False,"runtimeResearchPreviewAllowed":True,
        "researchPreviewStatus":"AI_SOURCE_BOUND_SIX_LOCALE_NOT_HUMAN_CERTIFIED",
        "additionalTranslationDrafts":[],"primaryResearch":None
    }

def transform(docs, source, ledger):
    rows=validate_source(source,ledger)
    out=copy.deepcopy(docs)
    cat,occ,idx=out["official_core.json"],out["occurrences_2026.json"],out["origin_review_index.json"]
    editions={l:out[f"editorial_{l}.json"] for l in LANGS}
    new={r["id"] for r in rows}
    previous={r["id"] for r in cat["records"]}
    if new & previous and new & previous != new:
        raise ValueError("partial prior campaign import")
    previously_imported=new <= previous
    count=TARGET if previously_imported else BEFORE
    if len(previous)!=count or cat["datasetVersion"] != (
        ledger["targetContentPackVersion"] if previously_imported else ledger["baselineContentPackVersion"]
    ):
        raise ValueError("wrong source catalog version or count")
    indexed={normalized(t) for r in cat["records"] if r["id"] not in new
             for t in [r["canonicalTitleEn"],*r.get("aliases",[]),*r.get("localizedTitles",{}).values()]}
    for row in rows:
        names={normalized(x) for x in [row["canonicalTitleEn"],*row["aliases"],*row["localizedTitles"].values()]}
        if names & indexed:
            raise ValueError(f"{row['id']}: canonical or translated alias already in catalog")
        if row["id"] in previous and next(x for x in cat["records"] if x["id"]==row["id"]) != canonical(row):
            raise ValueError(f"{row['id']}: immutable canonical drift")
    for lang in LANGS:
        existing={r["observanceId"]:r for r in editions[lang]["entries"]}
        if len(existing)!=count:
            raise ValueError(f"{lang}: existing locale count drift")
        for row in rows:
            if row["id"] in existing and existing[row["id"]] != article(row,lang):
                raise ValueError(f"{row['id']}: {lang} editorial drift")
    if previously_imported:
        return out,0
    if len(idx["records"])!=BEFORE or len(occ["dateIndex"])!=365:
        raise ValueError("origin ledger or civil calendar baseline mismatch")
    if {r["observanceId"] for r in idx["records"]} != previous:
        raise ValueError("origin ledger missing existing identities")
    for row in rows:
        rid=row["id"]
        cat["records"].append(canonical(row))
        idx["records"].append(origin(row))
        date_2026=row["dateVectors"]["2026"]
        occ["occurrences"].append({"observanceId":rid,"year":2026,"startDate":date_2026,
                                   "endDate":date_2026,"derivedFromRule":True,"ruleIndex":0})
        dates=[d for d in occ["dateIndex"] if d["date"]==date_2026]
        if len(dates)!=1:
            raise ValueError(f"{rid}: missing date cell in 2026")
        dates[0]["observanceIds"].append(rid)
        for lang in LANGS:
            editions[lang]["entries"].append(article(row,lang))
    cat["records"].sort(key=lambda x:x["id"])
    cat["datasetVersion"]=ledger["targetContentPackVersion"]
    occ["occurrences"].sort(key=lambda x:(x["startDate"],x["observanceId"]))
    occ["occurrenceCount"]=len(occ["occurrences"])
    for item in occ["dateIndex"]:
        item["observanceIds"]=sorted(set(item["observanceIds"]))
    idx["records"].sort(key=lambda x:x["observanceId"])
    idx["recordCount"]=idx["sourceCatalogCount"]=TARGET
    idx["datasetVersion"]=cat["datasetVersion"]
    idx["originStatusCounts"]=dict(Counter(x["originResearchStatus"] for x in idx["records"]))
    idx["sourceTiersCount"]=dict(Counter(t for x in idx["records"] for t in x["sourceTiers"]))
    for lang in LANGS:
        editions[lang]["entries"].sort(key=lambda x:x["observanceId"])
        editions[lang]["entryCount"]=TARGET
        editions[lang]["datasetVersion"]=cat["datasetVersion"]
    return out, COUNT

def execute(*,publish):
    ledger=load(MANIFEST)
    source=load(ROOT/ledger["sourceFile"])
    paths=["official_core.json","occurrences_2026.json","origin_review_index.json",*[f"editorial_{l}.json" for l in LANGS]]
    old={p:load(ASSETS/p) for p in paths}
    output,new=transform(old,source,ledger)
    if any(len(output[f"editorial_{l}.json"]["entries"])!=TARGET for l in LANGS):
        raise ValueError("new locale coverage incomplete")
    if not publish:
        if new or not RECEIPT.is_file():
            raise ValueError("verify requires imported source and receipt")
        receipt=load(RECEIPT)
        if (receipt.get("integratedNew")!=COUNT or receipt.get("runtimeCountAfter")!=TARGET
            or receipt.get("sourceGitBlobSha")!=ledger["sourceGitBlobSha"]):
            raise ValueError("missing exact-cohort evidence")
        return receipt
    if new!=COUNT:
        raise ValueError("duplicate campaign publication: use --verify")
    for path in paths:
        write(ASSETS/path, output[path])
    receipt={"schemaVersion":1,"mode":"FASTTRACK3_PRIMARY_GLOBAL41_RUNTIME",
             "integratedNew":COUNT,"researchLeads":len(source["records"]),
             "held":len(ledger["heldIds"]),"heldIds":ledger["heldIds"],
             "newIds":sorted(r["id"] for r in source["records"] if r["id"] in ledger["acceptedIds"]),
             "previousRuntimeCount":BEFORE,"runtimeCountAfter":TARGET,
             "visibleRuntimeCount":TARGET-EXCLUDED,"sixLocaleStories":COUNT*len(LANGS),
             "sourceGitBlobSha":ledger["sourceGitBlobSha"],
             "contentPackVersion":ledger["targetContentPackVersion"],
             "humanCertified":False,"storeReleased":False,"webReleased":False,
             "primaryWebPagesFetchedByCI":False}
    write(RECEIPT,receipt)
    return receipt

def main():
    parser=argparse.ArgumentParser()
    args=parser.add_mutually_exclusive_group(required=True)
    args.add_argument("--publish",action="store_true")
    args.add_argument("--verify",action="store_true")
    opts=parser.parse_args()
    report=execute(publish=opts.publish)
    print("FASTTRACK3_PRIMARY_GLOBAL41",json.dumps({
        x:report[x] for x in ("integratedNew","researchLeads","held","runtimeCountAfter",
                              "visibleRuntimeCount","sixLocaleStories","contentPackVersion")
    },sort_keys=True))

if __name__=="__main__":
    main()
