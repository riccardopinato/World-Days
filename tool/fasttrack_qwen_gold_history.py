#!/usr/bin/env python3
"""Translate 100 source-researched World Days histories into ES/FR/DE/PT via local Qwen.

No paid AI API, no automatic publication; all outputs retain source fingerprints
and per-record HOLD status until independent source and translation QA.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import signal
import sys

TARGETS=("es","fr","de","pt")
FIELDS=("heading","origin","promoter","purpose","facts")
SOURCE_VERSION="2026.12.01.4"
SOURCE_SHA="0f343468d99d5f37f8741d9ee839d82189922769"
QA="AI_TRANSLATION_STRUCTURAL_QA_PASS_NOT_HUMAN_CERTIFIED"
HOLD="HOLD_TRANSLATION_QA"
YEAR=re.compile(r"(?<!\d)[1-9]\d{2,3}(?!\d)")
MARKERS={
 "es":("el","la","los","las","del","por","se","para","fue","una"),
 "fr":("le","la","les","des","pour","avec","dans","sur","cette","une"),
 "de":("der","die","das","und","mit","für","den","eine","wurde","ist"),
 "pt":("o","a","os","as","uma","para","com","pela","pelo","foi")
}
STOP=False

def load(p):
 return json.loads(Path(p).read_text(encoding="utf-8"))

def save(p,obj):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 tmp=p.with_name(p.name+".tmp")
 tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
 tmp.replace(p)

def fingerprint(x):
 raw=json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"))
 return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def validate(batch):
 if (batch.get("mode")!="WORLD_DAYS_GOLD_STORY_SOURCE_PINNED_TRANSLATION_100"
     or batch.get("sourceCatalogVersion")!=SOURCE_VERSION
     or batch.get("recordCount")!=100 or batch.get("localeTasks")!=400
     or batch.get("sourceLocales")!=["en","it"]
     or batch.get("targetLocales")!=list(TARGETS)
     or batch.get("publicationAuthorized") is not False):
  raise ValueError("unapproved source-wave contract")
 rows=batch.get("records",[])
 if len(rows)!=100 or len({x["observanceId"] for x in rows})!=100:
  raise ValueError("duplicate or incomplete 100-ID source wave")
 for row in rows:
  source=row["research"]
  if (row["researchInputSha256"]!=fingerprint(source)
      or source["id"]!=row["observanceId"]
      or not source["sourceUrls"]
      or any(not u.startswith("https://") for u in source["sourceUrls"])
      or set(source["source"])!={"en","it"}
      or row.get("translationDrafts")!={}):
   raise ValueError("untrusted original source: "+row["observanceId"])
  for locale in ("en","it"):
   block=source["source"][locale]
   if (set(block)!=set(FIELDS) or
       any(not isinstance(block[k],str) or not block[k].strip() for k in FIELDS[:-1])
       or not isinstance(block["facts"],list)
       or not 2<=len(block["facts"])<=5):
    raise ValueError("invalid researched source text")
 return rows

def years(text):
 return set(YEAR.findall(text))

def quality(original,translated,lang):
 if lang not in TARGETS or not isinstance(translated,dict) or set(translated)!=set(FIELDS):
  return "HOLD_WRONG_JSON_FIELDS"
 if not isinstance(translated["facts"],list) or len(translated["facts"])!=len(original["facts"]):
  return "HOLD_FACT_COUNT"
 for k in FIELDS:
  pairs=zip(original[k],translated[k]) if k=="facts" else [(original[k],translated[k])]
  for en,local in pairs:
   if not isinstance(local,str) or not local.strip():
    return "HOLD_MISSING_"+k
   if len(local)<max(12,int(len(en)*.40)) or len(local)>max(120,int(len(en)*2.7)):
    return "HOLD_TRUNCATION_"+k
   if len(en)>85 and en.strip().casefold()==local.strip().casefold():
    return "HOLD_UNTRANSLATED_"+k
   if years(en)!=years(local):
    return "HOLD_YEAR_CHANGED_"+k
   for acronym in ("UNESCO","UNICEF","WHO","FAO","UNEP","UNHCR"):
    if acronym in en and acronym not in local:
     return "HOLD_INSTITUTION_CHANGED_"+k
 text=" ".join(translated[k] if k!="facts" else " ".join(translated[k]) for k in FIELDS)
 tokens=set(re.findall(r"[^\W\d_]+",text.casefold(),re.UNICODE))
 if len(tokens.intersection(MARKERS[lang]))<2:
  return "HOLD_LANGUAGE_PLAUSIBILITY"
 if re.search(r"(here is the translation|as an ai|i cannot|insufficient evidence)",text,re.I):
  return "HOLD_META_RESPONSE"
 return QA

def prompt(item,lang,error=None):
 names={"es":"Spanish","fr":"French","de":"German","pt":"Portuguese"}
 instruction=(
  "Translate ALL five structured World Days historical source fields into fluent "+names[lang]+". "
  "Output a single JSON object with exactly heading, origin, promoter, purpose and facts (array of strings). "
  "Preserve ALL years/dates, founding acts, original named organizations, facts in their order, and uncertainty. "
  "Translate the whole text, not a short summary. Do not invent historical facts, resolutions or founders. "
  "Use Western digits, no markdown or preface. "
  +(("Fix this prior QA failure: "+error+". ") if error else "")
 )
 body="English original:\n"+json.dumps(item["research"]["source"]["en"],ensure_ascii=False)
 body+="\nItalian source for disambiguation:\n"+json.dumps(item["research"]["source"]["it"],ensure_ascii=False)
 return [{"role":"system","content":instruction},{"role":"user","content":body}]

def infer(model,row,lang):
 issue=None
 for attempt in (1,2):
  try:
   response=model.create_chat_completion(messages=prompt(row,lang,issue),
       temperature=0.1,top_p=0.9,max_tokens=1600,
       response_format={"type":"json_object"})
   raw=response["choices"][0]["message"]["content"].strip()
   candidate=json.loads(raw)
   issue=quality(row["research"]["source"]["en"],candidate,lang)
   if issue==QA:
    return {"observanceId":row["observanceId"],"locale":lang,
     "sourceSha256":row["researchInputSha256"],"status":QA,
     "translation":candidate,"attempts":attempt,"issues":[],
     "runtimePublished":False,"humanCertified":False}
  except Exception as exc:
   issue="HOLD_MODEL_ERROR_"+type(exc).__name__
 return {"observanceId":row["observanceId"],"locale":lang,
  "sourceSha256":row["researchInputSha256"],"status":HOLD,
  "translation":None,"attempts":2,"issues":[issue],
  "runtimePublished":False,"humanCertified":False}

def interrupt(*_):
 global STOP
 STOP=True

def resume_structurally_validated(review, batch, lang):
 """Recover only previously passing translations with exact source witnesses.

 The old Qwen run ended with SIGKILL but its review ledger retained 270
 passing locale slots. None of those should be re-inferred, or trusted
 without a fresh original-source match and QA.
 """
 rows=validate(batch)
 if (review.get("schemaVersion")!=1
     or review.get("mode")!="GOLD_HISTORICAL_STORY_QWEN_100_REVIEW_ONLY"
     or review.get("sourceMainSha")!=SOURCE_SHA
     or review.get("sourceCatalogVersion")!=SOURCE_VERSION
     or review.get("eligibleSourceIds")!=100
     or review.get("runtimePublished") is not False
     or review.get("publicationAuthorized") is not False
     or review.get("humanCertified") is not False
     or lang not in TARGETS):
  raise ValueError("REVIEW_SOURCE_MISMATCH_OR_EARLY_PUBLICATION")
 by_id={x["observanceId"]:x for x in rows}
 entries=review.get("records",[])
 if len(entries)!=100 or {x.get("observanceId") for x in entries}!=set(by_id):
  raise ValueError("REVIEW_NOT_EXACT_100_SOURCE_IDS")
 if len({x["observanceId"] for x in entries})!=100:
  raise ValueError("REVIEW_DUPLICATE_SOURCE_ID")
 ready={}
 for entry in entries:
  rid=entry["observanceId"]
  original=by_id[rid]
  if (entry.get("sourceSha256")!=original["researchInputSha256"]
      or entry.get("sources")!=original["research"]["sourceUrls"]
      or entry.get("runtimePublished") is not False):
   raise ValueError("REVIEW_UNTRUSTED_OR_CHANGED_SOURCE:"+rid)
  localized=entry.get("locales",{}).get(lang,{})
  if localized.get("status")!=QA:
   continue
  translated=localized.get("translation")
  if quality(original["research"]["source"]["en"],translated,lang)!=QA:
   raise ValueError("REVIEW_CLAIMED_QA_BUT_TRANSLATION_FAILS:"+rid+":"+lang)
  ready[rid]={"observanceId":rid,"locale":lang,
              "sourceSha256":original["researchInputSha256"],
              "translation":translated,"status":QA,
              "attempts":0,"issues":[],"runtimePublished":False,
              "humanCertified":False}
 return ready


def translate(batch,lang,model_path,out,limit=100,resume_review=None):
 rows=validate(batch)
 if lang not in TARGETS or not 1<=limit<=100:
  raise ValueError("invalid translation lane")
 previous=load(out) if Path(out).exists() else {}
 if previous and (previous["locale"]!=lang or previous["sourceMainSha"]!=SOURCE_SHA):
  raise ValueError("checkpoint from different source")
 done={r["observanceId"]:r for r in previous.get("records",[])}
 originals={row["observanceId"]:row for row in rows}
 for id_,prior in done.items():
  if id_ not in originals or prior.get("sourceSha256")!=originals[id_]["researchInputSha256"]:
   raise ValueError("CHECKPOINT_SOURCE_MISMATCH:"+id_)
  if prior.get("status")==QA and quality(
      originals[id_]["research"]["source"]["en"],prior.get("translation"),lang)!=QA:
   raise ValueError("CHECKPOINT_INVALID_QA:"+id_)
 if resume_review is not None:
  restored=resume_structurally_validated(resume_review,batch,lang)
  # Never discard success from either source; review is immutable evidence.
  done.update(restored)
 print("GOLD_TRANSLATION_43_RESUMED",lang,
       sum(x["status"]==QA for x in done.values()),
       "remaining",sum(x["observanceId"] not in done or done[x["observanceId"]].get("status")!=QA
                       for x in rows[:limit]),flush=True)

 signal.signal(signal.SIGINT,interrupt)
 signal.signal(signal.SIGTERM,interrupt)
 # Avoid model initialization entirely when the pinned snapshot is complete.
 remaining=[item for item in rows[:limit]
            if done.get(item["observanceId"],{}).get("status")!=QA]
 if remaining:
  from llama_cpp import Llama
  model=Llama(model_path=str(model_path),n_ctx=4096,n_threads=4,n_gpu_layers=0,verbose=False)
 else:
  model=None
 for item in rows[:limit]:
  if STOP:break
  rid=item["observanceId"]
  prior=done.get(rid,{})
  if prior.get("status")==QA and prior.get("sourceSha256")==item["researchInputSha256"]:
   continue
  done[rid]=infer(model,item,lang)
  packet={"schemaVersion":1,"locale":lang,"sourceMainSha":SOURCE_SHA,
   "sourceCatalogVersion":SOURCE_VERSION,"expectedTotal":100,
   "publicationAuthorized":False,"humanCertified":False,
   "processedCount":len(done),"records":sorted(done.values(),key=lambda x:x["observanceId"])}
  save(out,packet)
  print("GOLD_TRANSLATION",lang,rid,done[rid]["status"],flush=True)
 if not Path(out).exists():
  save(out,{"schemaVersion":1,"locale":lang,"sourceMainSha":SOURCE_SHA,
   "sourceCatalogVersion":SOURCE_VERSION,"expectedTotal":100,
   "publicationAuthorized":False,"humanCertified":False,
   "processedCount":0,"records":[]})

def finish(batch,packets):
 rows=validate(batch)
 originals={r["observanceId"]:r for r in rows}
 result={rid:{"observanceId":rid,"sourceSha256":r["researchInputSha256"],
      "sources":r["research"]["sourceUrls"],"locales":{},"runtimePublished":False}
      for rid,r in originals.items()}
 for lang,doc in packets.items():
  if (lang not in TARGETS or doc["locale"]!=lang
      or doc["sourceMainSha"]!=SOURCE_SHA
      or doc["sourceCatalogVersion"]!=SOURCE_VERSION
      or doc.get("publicationAuthorized") is not False):
   raise ValueError("mixed-source or unapproved locale packet")
  seen=set()
  for item in doc["records"]:
   rid=item["observanceId"]
   if rid not in originals or rid in seen or item["sourceSha256"]!=originals[rid]["researchInputSha256"]:
    raise ValueError("duplicate or wrong source ID")
   seen.add(rid)
   verdict=quality(originals[rid]["research"]["source"]["en"],item.get("translation"),lang)
   if item.get("status")!=QA or verdict!=QA or item.get("runtimePublished") is not False:
    result[rid]["locales"][lang]={"status":HOLD,"translation":None,"issues":[verdict]}
   else:
    result[rid]["locales"][lang]={"status":QA,"translation":item["translation"],"issues":[]}
 for row in result.values():
  row["pendingLocales"]=[lang for lang in TARGETS if row["locales"].get(lang,{}).get("status")!=QA]
  row["status"]="REVIEW_READY_HOLD_PUBLICATION" if not row["pendingLocales"] else "HOLD_PARTIAL"
 ready=sum(not r["pendingLocales"] for r in result.values())
 passed=sum(item["status"]==QA for r in result.values() for item in r["locales"].values())
 return {"schemaVersion":1,"mode":"GOLD_HISTORICAL_STORY_QWEN_100_REVIEW_ONLY",
  "sourceMainSha":SOURCE_SHA,"sourceCatalogVersion":SOURCE_VERSION,
  "eligibleSourceIds":100,"fourLocaleReadyIds":ready,
  "localePairsPassingQa":passed,"localePairsRemaining":400-passed,
  "runtimePublished":False,"publicationAuthorized":False,
  "humanCertified":False,"records":[result[k] for k in sorted(result)]}

def main():
 ap=argparse.ArgumentParser()
 cmd=ap.add_subparsers(dest="command",required=True)
 p=cmd.add_parser("prepare");p.add_argument("--source",required=True);p.add_argument("--out",required=True)
 t=cmd.add_parser("translate");t.add_argument("--gate",required=True);t.add_argument("--locale",required=True)
 t.add_argument("--model",required=True);t.add_argument("--out",required=True)
 t.add_argument("--limit",type=int,default=100)
 t.add_argument("--resume-review",help="Pinned prior 100-ID AI review ledger; only reuse PASS after revalidation")
 f=cmd.add_parser("finish");f.add_argument("--gate",required=True)
 f.add_argument("--translations",required=True);f.add_argument("--out",required=True)
 a=ap.parse_args()
 if a.command=="prepare":
  data=load(a.source);validate(data);save(a.out,data)
  print("GOLD_STORY_QWEN_SOURCE_GATE",100,400)
 elif a.command=="translate":
  translate(load(a.gate),a.locale,a.model,a.out,a.limit,
            load(a.resume_review) if a.resume_review else None)
 else:
  d=Path(a.translations)
  packets={lang:load(d/("translation_"+lang+".json")) for lang in TARGETS
           if (d/("translation_"+lang+".json")).exists()}
  if not packets:raise ValueError("no actual AI translations provided")
  doc=finish(load(a.gate),packets);save(a.out,doc)
  print("GOLD_STORY_QWEN_REVIEW",json.dumps({
   "readyIds":doc["fourLocaleReadyIds"],
   "localePairsPassingQa":doc["localePairsPassingQa"],
   "remainingPairs":doc["localePairsRemaining"],
   "published":False},sort_keys=True))
if __name__=="__main__":main()
