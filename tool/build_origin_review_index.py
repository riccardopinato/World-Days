#!/usr/bin/env python3
"""Build per-observance origin-research ledger without inventing histories.

Each canonical ID is accounted for. Exactly source-researched stories get rich
origin, promoter, purpose and fact fields. Legacy editorial remains independently
labelled rather than retroactively claiming a new historical source audit.
"""
from collections import Counter,defaultdict
SIX_LOCALES=("en","it","es","fr","de","pt")

def load_explicit_six_locale_preview():
 """Pin original Git blobs and explicit IDs; never auto-promote any future draft."""
 import hashlib
 manifest=json.loads(SIX_LOCALE_MANIFEST.read_text(encoding="utf-8"))
 assert manifest["schemaVersion"]==1
 assert manifest["mode"]=="SOURCE_STRUCTURED_SIX_LOCALE_PREVIEW_PINNED_NOT_HUMAN_CERTIFIED"
 assert manifest["locales"]==list(SIX_LOCALES)
 assert manifest["nativeHumanReviewClaimed"] is False
 assert manifest["runtimeRichEditorialApproved"] is False
 assert manifest["sourcePageLiveReverified"] is False
 approved=set()
 for cohort in manifest["candidates"]:
  path=ROOT/cohort["sourceFile"]
  assert path.is_relative_to(ROOT/"data/editorial/batches")
  raw=path.read_bytes()
  actual=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
  assert actual==cohort["sourceGitBlobSha"],("source blob changed",path)
  source=json.loads(raw)
  source_by_id={v["observanceId"]:v for v in source["records"]}
  assert len(source_by_id)==len(source["records"])
  assert len(cohort["observanceIds"])==len(set(cohort["observanceIds"]))
  for oid in cohort["observanceIds"]:
   assert oid not in approved and oid in source_by_id,("unknown or duplicate promoted ID",oid)
   story=source_by_id[oid]
   assert set(story["locale"])==set(SIX_LOCALES),(oid,"not all source-locales present")
   assert story["sources"] and all(urlsplit(s).scheme=="https" for s in story["sources"])
   for lang,body in story["locale"].items():
    assert all(len(body[k].strip())>(18 if k=="heading" else 40)
               for k in ("heading","origin","promoter","purpose")),(oid,lang)
    assert 2<=len(body["facts"])<=5
    assert all(len(f.strip())>=25 for f in body["facts"]),(oid,lang)
   approved.add(oid)
 assert len(approved)==5,"Pinned first wave is exactly five originals"
 return approved

from pathlib import Path
from urllib.parse import urlsplit
import json

ROOT=Path(__file__).resolve().parents[1]
SIX_LOCALE_MANIFEST=ROOT/"data/editorial/admissions/gold_story_source_sixlocale_wave01_20261201.json"
CATALOG=ROOT/"assets/data/official_core.json"
LEGACY=ROOT/"assets/data/editorial_en.json"
BATCH=ROOT/"data/editorial/batches/origin_stories_primary_20261111.json"
OUT=ROOT/"assets/data/origin_review_index.json"
REPORT=ROOT/"reports/origin_review_coverage.json"

def load_curated_gold_two(stories):
 """Add only two source-checked AI translations, without modifying original batches.

 The complete original wave15 Git blob and individual source narratives are
 pinned. This is AI-assisted copy with factual cross-check, not an external
 human translator certification. No generic Qwen PASS is publishable here.
 """
 import hashlib
 import re
 path=ROOT/"data/editorial/admissions/gold_history_curated_two_20261202.json"
 manifest=json.loads(path.read_text(encoding="utf-8"))
 assert manifest["schemaVersion"]==1
 assert manifest["mode"]=="SOURCE_VERIFIED_CURATED_SIX_LOCALE_GOLD_HISTORY_OVERLAY"
 assert manifest["sourceFile"]=="data/editorial/batches/origin_stories_wave15_20261112.json"
 assert manifest["sourcePageLiveChecks"] and all(urlsplit(s).scheme=="https" for s in manifest["sourcePageLiveChecks"])
 assert manifest["independentlyHumanCertified"] is False
 assert manifest["runtimeRichEditorialApproved"] is False
 raw=(ROOT/manifest["sourceFile"]).read_bytes()
 blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
 assert blob==manifest["sourceGitBlobSha"],"curated historic source version changed"
 original={r["observanceId"]:r for r in json.loads(raw)["records"]}
 expected={"international-asteroid-day","global-day-of-parents"}
 found=set()
 valid_fields={"heading","origin","promoter","purpose","facts"}
 years=lambda text:set(re.findall(r"(?<!\\d)[1-9]\\d{2,3}(?!\\d)",text))
 for row in manifest["candidates"]:
  oid=row["observanceId"]
  assert oid in expected and oid not in found
  assert oid in original and oid in stories
  assert stories[oid]==original[oid],("curated original differs from pinned source",oid)
  source_locale=original[oid]["locale"]
  assert set(source_locale)>={"en","it"} and len(source_locale)==2
  localized=row["locales"]
  assert {"es","fr","de","pt"}<=set(localized)<=set(("es","fr","de","pt","it"))
  assert "it" not in localized or oid=="global-day-of-parents"
  for lang,copy in localized.items():
   assert set(copy)==valid_fields,(oid,lang)
   english=source_locale["it" if lang=="it" else "en"]
   assert isinstance(copy["facts"],list) and len(copy["facts"])==len(english["facts"])
   for field in ("heading","origin","promoter","purpose"):
    target=copy[field]
    assert isinstance(target,str) and len(target.strip())>(18 if field=="heading" else 40),(oid,lang,field)
    assert years(target)==years(english[field]),(oid,lang,field,"year mismatch")
   for en_fact,translated in zip(english["facts"],copy["facts"]):
    assert isinstance(translated,str) and len(translated.strip())>=25
    assert years(translated)==years(en_fact),(oid,lang,"fact-year mismatch")
  updated=dict(original[oid])
  updated["locale"]={**source_locale,**localized}
  assert set(updated["locale"])==set(SIX_LOCALES)
  stories[oid]=updated
  found.add(oid)
 assert found==expected,"curated historical admissions incomplete"
 return found


def run():
 catalog=json.loads(CATALOG.read_text(encoding="utf-8"))
 legacy=json.loads(LEGACY.read_text(encoding="utf-8"))
 records=catalog["records"]
 ids={r["id"] for r in records}
 assert len(ids)==len(records)>=1111
 old_ids={e["observanceId"] for e in legacy["entries"]}
 assert len(old_ids)==len(legacy["entries"])==56
 assert old_ids<=ids
 # The initial four-stories file is immutable in meaning; later source-backed
 # waves are separate append-only batches, discovered deterministically.
 batch_files=[BATCH]+sorted((ROOT/"data/editorial/batches").glob("origin_stories_wave*.json"))
 stories={}
 story_reviewed_at={}
 for batch_file in batch_files:
  batch=json.loads(batch_file.read_text(encoding="utf-8"))
  assert batch["status"]=="SOURCE_CHECKED_EDITORIAL_NOT_1111_ALL_COMPLETE",batch_file
  assert batch["count"]==len(batch["records"]),batch_file
  assert batch["reviewedOn"] and len(batch["reviewedOn"])==10,batch_file
  for item in batch["records"]:
   oid=item["observanceId"]
   assert oid not in stories,("duplicate source-researched origin",oid,batch_file)
   assert oid in ids,("origin absent canonical catalog",oid,batch_file)
   stories[oid]=item
   story_reviewed_at[oid]=batch["reviewedOn"]
 assert len(stories)>=4
 six_locale_preview=load_explicit_six_locale_preview()
 curated_gold_two=load_curated_gold_two(stories)
 assert not six_locale_preview.intersection(curated_gold_two), "duplicate six-locale admission"
 six_locale_preview|=curated_gold_two
 assert six_locale_preview<=set(stories), "source-pinned identity missing from research ledger"
 result=[]
 source_tiers=Counter()
 by_status=Counter()
 by_scope=Counter()
 unknown_years=0
 by_country=Counter()
 no_source=[]
 for record in records:
  rid=record["id"]
  source_urls=[x["url"] for x in record.get("sources",[])]
  tiers=[x["tier"] for x in record.get("sources",[])]
  assert len(source_urls)>0,("no source",rid)
  for url in source_urls:
   parsed=urlsplit(url)
   assert parsed.scheme=="https" and parsed.hostname,("invalid source",rid,url)
  for t in tiers:
   assert t in {"A_PRIMARY","B_INSTITUTIONAL","C_DISCOVERY","D_ORIGINATOR"},(rid,t)
   source_tiers[t]+=1
  by_scope[record["scope"]]+=1
  if record["scope"]=="NATIONAL":
   assert len(record["countries"])==1
   by_country[record["countries"][0]]+=1
  else:
   assert record["scope"]=="GLOBAL" and not record["countries"]
  year=record.get("introducedYear")
  if year is None:unknown_years+=1
  else:
   assert isinstance(year,int) and 1800<=year<=2026
   assert record.get("introducedYearSource") in source_urls
  story=stories.get(rid)
  status="SOURCE_INDEX_ONLY_ORIGIN_NOT_RESEARCHED"
  if rid in old_ids:status="LEGACY_EDITORIAL_EXISTS_ORIGIN_NOT_RECERTIFIED"
  if story is not None:status="PRIMARY_RESEARCHED_ORIGIN_IT_EN"
  by_status[status]+=1
  readable_locales=list(SIX_LOCALES) if rid in six_locale_preview else (["en","it"] if story else [])
  entry={
   "observanceId":rid,
   "scope":record["scope"],
   "countries":record["countries"],
   "periodKind":record["periodKind"],
   "authority":record["authority"]["name"],
   "officiality":record["authority"]["officiality"],
   "sourceTiers":tiers,
   "canonicalSourceUrls":source_urls,
   "introducedYear":year,
   "originResearchStatus":status,
   "editorialTranslationStatus":("SIX_LOCALE_AI_SOURCE_LINKED_NOT_HUMAN_CERTIFIED" if rid in six_locale_preview else "IT_EN_RESEARCHED_OTHERS_FALLBACK_EN" if story else "NO_NEW_ORIGIN_TEXT"),
   "sourceStructuredLocaleCodes":readable_locales,
   "sourceSixLocalePreviewQualified":rid in six_locale_preview,
   # Factual source research is not qualified six-locale rich-editorial approval.
   # Fail closed until an independent approval record and reviewer gate exist.
   "runtimeRichEditorialApproved":False,
   # A source-linked original history may be shown as explicitly labelled
   # research while the six-language Rich Editorial gate stays closed.
   "runtimeResearchPreviewAllowed":story is not None,
   "researchPreviewStatus":("SOURCE_RESEARCHED_SIX_LOCALE_AI_QA_NOT_HUMAN_CERTIFIED" if rid in six_locale_preview else "SOURCE_RESEARCHED_EN_IT_NOT_HUMAN_CERTIFIED" if story else None),
   "additionalTranslationDrafts":sorted(set(story["locale"])-set(readable_locales)) if story else [],
   "primaryResearch":None,
  }
  if story:
   assert story["sources"] and all(urlsplit(u).scheme=="https" for u in story["sources"])
   assert {"it","en"} <= set(story["locale"]) <= {"it","en","es","fr","de","pt"}
   for locale in story["locale"]:
    content=story["locale"][locale]
    for field in ("heading","origin","promoter","purpose"):
     assert isinstance(content[field],str) and len(content[field])>(18 if field=="heading" else 40),(rid,locale,field)
    assert 2<=len(content["facts"])<=5
    assert all(len(fact)>=25 for fact in content["facts"])
   if year is not None:
    assert story["introducedYear"]==year,(rid,year,story["introducedYear"])
   entry["primaryResearch"]={
    "reviewedAt":story_reviewed_at[rid],
    "sourceUrls":story["sources"],
    "introducedYear":story["introducedYear"],
    "firstObservedYear":story["firstObservedYear"],
    "locale":story["locale"],
   }
  result.append(entry)
 assert len(result)==len(ids)>=1111, "canonical provenance ledger must be complete"
 assert len({x["observanceId"] for x in result})==len(ids)
 assert sum(by_status.values())==len(ids)
 assert sum(by_scope.values())==len(ids)
 assert by_scope["GLOBAL"]>=289 and by_scope["NATIONAL"]>=822,by_scope
 assert len(by_country)>=193,len(by_country)
 payload={
  "schemaVersion":1,
  "datasetVersion":catalog["datasetVersion"],
  "sourceCatalogCount":len(records),
  "recordCount":len(result),
  "coverage":"ALL_CANONICAL_ACCOUNTED_FOR_NOT_ALL_HISTORIES_CERTIFIED",
  "reviewedRichOriginCount":len(stories),
  "sourceSixLocalePreviewCount":len(six_locale_preview),
  "sourceCuratedGoldHistoricalCount":len(curated_gold_two),
  "sourceSixLocalePreviewIds":sorted(six_locale_preview),
  "legacyReviewedEditorialCount":len(old_ids),
  "sourceTiersCount":dict(source_tiers),
  "originStatusCounts":dict(by_status),
  "records":sorted(result,key=lambda x:x["observanceId"]),
 }
 REPORT.parent.mkdir(parents=True,exist_ok=True)
 OUT.parent.mkdir(parents=True,exist_ok=True)
 OUT.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 report={
  "schemaVersion":1,
  "datasetVersion":catalog["datasetVersion"],
  "allIdSourceProvenanceChecked":len(records),
  "richOriginNewPrimaryResearch":len(stories),
  "legacyReviewedEditorialEntries":len(old_ids),
  "originPendingCount":len(records)-len(stories),
  "originStatusCounts":dict(by_status),
  "scope":dict(by_scope),
  "countryMarkets":len(by_country),
  "introducedYearKnown":len(records)-unknown_years,
  "introducedYearUnknown":unknown_years,
  "sourceTierOccurrences":dict(source_tiers),
  "limitation":"Identifier/source/schema/recurrence validation is not human historical certification of individual entries; the outstanding history count is recorded separately.",
 }
 REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print("ORIGIN_REVIEW_COVERAGE",json.dumps(report,ensure_ascii=False,sort_keys=True))
 return payload

if __name__=="__main__":
 run()
