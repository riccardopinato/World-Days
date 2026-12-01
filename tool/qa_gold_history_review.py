#!/usr/bin/env python3
"""Independent audit of Qwen historical translations, no runtime admission.

Runs on exact 100 approved EN/IT source dossiers plus the generated four-locale
review ledger. Never mistakes structurally passing AI output for a published day.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys
# Support both CLI execution (python tool/qa_...py) and package imports in tests.
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tool.fasttrack_qwen_gold_history import validate,quality,QA,TARGETS,HOLD,SOURCE_SHA,SOURCE_VERSION

def inspect(source,review):
 originals=validate(source)
 source_by_id={r["observanceId"]:r for r in originals}
 if (review.get("schemaVersion")!=1 or
     review.get("mode")!="GOLD_HISTORICAL_STORY_QWEN_100_REVIEW_ONLY" or
     review.get("sourceMainSha")!=SOURCE_SHA or
     review.get("sourceCatalogVersion")!=SOURCE_VERSION or
     review.get("eligibleSourceIds")!=100 or
     review.get("publicationAuthorized") is not False or
     review.get("runtimePublished") is not False or
     review.get("humanCertified") is not False):
  raise ValueError("unapproved review output or changed source SHA")
 entries=review.get("records",[])
 if len(entries)!=100 or {x["observanceId"] for x in entries}!=set(source_by_id):
  raise ValueError("review does not exactly cover the source's 100 IDs")
 if len({x["observanceId"] for x in entries})!=100:
  raise ValueError("duplicate review IDs")
 ready=0
 pair_count=0
 per_locale=Counter()
 issues=Counter()
 details=[]
 dedupe={}
 for row in entries:
  rid=row["observanceId"]; original=source_by_id[rid]
  research=original["research"]
  if (row["sourceSha256"]!=original["researchInputSha256"]
      or row.get("sources")!=research["sourceUrls"]
      or row.get("runtimePublished") is not False):
   raise ValueError("review contains mutated founding evidence: "+rid)
  seen_locales=set(row["locales"])
  if seen_locales-set(TARGETS):
   raise ValueError("unknown source locale")
  flags={}
  errors=[]
  for loc in TARGETS:
   local=row["locales"].get(loc)
   if not local or local.get("status")!=QA:
    flags[loc]=False
    errors.append(loc+":UNTRANSLATED_OR_HOLD")
    issues["UNTRANSLATED_OR_HOLD"]+=1
    continue
   result=local.get("translation")
   verdict=quality(research["source"]["en"],result,loc)
   if verdict!=QA:
    flags[loc]=False;errors.append(loc+":"+verdict);issues[verdict]+=1
    continue
   # Identical specific historical paragraphs across different ID/locale
   # pairs indicate generic reuse or a duplicated model completion.
   origin=result["origin"].strip().casefold()
   k=(loc,origin)
   if k in dedupe:
    flags[loc]=False;errors.append(loc+":DUPLICATED_HISTORICAL_PARAGRAPH")
    issues["DUPLICATED_HISTORICAL_PARAGRAPH"]+=1
    continue
   dedupe[k]=rid
   flags[loc]=True
   pair_count+=1
   per_locale[loc]+=1
  has_four=all(flags.get(loc) for loc in TARGETS)
  if has_four:ready+=1
  details.append({"observanceId":rid,"fourLocaleReadyForSemanticReview":has_four,
   "completeTargetLocales":[loc for loc in TARGETS if flags.get(loc)],
   "remainingTargetLocales":[loc for loc in TARGETS if not flags.get(loc)],
   "issues":errors, "sourceReviewDate":research["reviewedAt"],
   "publicationAuthorized":False})
 if review["fourLocaleReadyIds"]!=sum(
      all(x["locales"].get(loc,{}).get("status")==QA for loc in TARGETS)
      for x in entries):
  raise ValueError("generated readiness counter doesn't match locale flags")
 if pair_count>review["localePairsPassingQa"]:
  raise ValueError("independent QA cannot add model-passing records")
 return {"schemaVersion":1,"mode":"WORLD_DAYS_GOLD_HISTORY_100_INDEPENDENT_QA_HOLD",
  "sourceMainSha":SOURCE_SHA,"sourceCatalogVersion":SOURCE_VERSION,
  "sourceIds":100,"totalLocalePairs":400,
  "localePairsPassingIndependentQa":pair_count,
  "fourLocaleReadyForSemanticReview":ready,
  "remainingLocalePairs":400-pair_count,
  "perLocalePassing":dict(per_locale),"issues":dict(issues),
  "publicationAuthorized":False,"humanCertified":False,
  "runtimePublished":False,"records":sorted(details,key=lambda x:x["observanceId"])}

def main():
 parser=argparse.ArgumentParser()
 parser.add_argument("--source",required=True)
 parser.add_argument("--review",required=True)
 parser.add_argument("--out",required=True)
 args=parser.parse_args()
 result=inspect(json.loads(Path(args.source).read_text(encoding="utf-8")),
                json.loads(Path(args.review).read_text(encoding="utf-8")))
 p=Path(args.out);p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
 print("GOLD_HISTORY_100_INDEPENDENT_QA",json.dumps({
 "sourceIds":100,"verifiedPairs":result["localePairsPassingIndependentQa"],
 "fourLocaleReady":result["fourLocaleReadyForSemanticReview"],
 "remainingPairs":result["remainingLocalePairs"],"published":False}))
if __name__=="__main__":main()
