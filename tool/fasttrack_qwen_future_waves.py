#!/usr/bin/env python3
"""Real Qwen CPU-only source histories, disjoint waves 02-04, review only.

Input: 220 already researched EN/IT originals in a commit-pinned CI artifact.
Output: four-locale translation checkpoints and separate HOLD review ledgers.
Never adds/invents canonical days, facts, founders, or runtime publications.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import signal
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tool.fasttrack_qwen_gold_history import QA,HOLD,TARGETS,FIELDS,fingerprint,quality,load,save
from tool.qa_gold_history_review import semantic_outlier
from tool.repair_gold_history_semantic import generate

SOURCE_SHA = "0f343468d99d5f37f8741d9ee839d82189922769"
SOURCE_MODE = "WORLD_DAYS_GOLD_HISTORY_NEXT_SOURCE_ONLY_BATCH"
MODE = "WORLD_DAYS_GOLD_HISTORY_FUTURE_QWEN_HOLD_4_LOCALES"
EXCLUDED_ANNIVERSARY_IDS = frozenset({"kr-w10-admiral-yi-sun-sin-birthday-commemoration"})
STOP = False


def stop(*_):
    global STOP
    STOP = True


def validate(batch):
    if (batch.get("schemaVersion")!=1 or batch.get("mode")!=SOURCE_MODE
            or batch.get("sourceMainSha")!=SOURCE_SHA
            or batch.get("wave") not in (2,3,4)
            or batch.get("modelExecuted") is not False
            or batch.get("publicationAuthorized") is not False
            or batch.get("sourceLocales")!=["en","it"]
            or batch.get("targetLocales")!=list(TARGETS)):
        raise ValueError("UNAPPROVED_FUTURE_SOURCE_BATCH")
    rows=batch.get("records",[])
    if (not rows or len(rows)!=batch.get("recordCount")
            or len(rows)>100 or batch.get("localeTasks")!=4*len(rows)
            or len(set(r["observanceId"] for r in rows))!=len(rows)):
        raise ValueError("INVALID_SOURCE_COHORT_SIZE_OR_IDENTITY")
    for row in rows:
        src=row["research"]
        if (row["observanceId"]!=src["id"]
                or fingerprint(src)!=row["researchInputSha256"]
                or row.get("publicationAuthorized") is not False
                or row.get("translationDrafts")!={}
                or src.get("sourceUrls")==[]
                or not all(url.startswith("https://") for url in src["sourceUrls"])
                or set(src["source"])!={"en","it"}):
            raise ValueError("CHANGED_SOURCE_WITNESS:"+row["observanceId"])
        for lang in ("en","it"):
            block=src["source"][lang]
            if (set(block)!=set(FIELDS) or
                    any(not isinstance(block[k],str) or not block[k].strip()
                        for k in FIELDS[:-1])
                    or not isinstance(block["facts"],list)
                    or not 2<=len(block["facts"])<=5):
                raise ValueError("INCOMPLETE_ORIGINAL:"+row["observanceId"])
    return rows


def validate_cohorts(packs,manifest,first):
    if (manifest.get("schemaVersion")!=1
            or manifest.get("mode")!="FASTTRACK43_GOLD_HISTORY_FUTURE_SOURCE_PLAN"
            or manifest.get("sourceMainSha")!=SOURCE_SHA
            or manifest.get("publicationAuthorized") is not False
            or manifest.get("modelExecuted") is not False
            or manifest.get("runtimePublished") is not False):
        raise ValueError("UNTRUSTED_FUTURE_MANIFEST")
    initial=[x["observanceId"] for x in first["records"]]
    if (len(initial)!=100 or len(set(initial))!=100
            or first.get("publicationAuthorized") is not False):
        raise ValueError("INVALID_FIRST_WAVE_ID_SET")
    planned=manifest["futureBatches"]
    if [q["wave"] for q in planned]!=[2,3,4]:
        raise ValueError("SOURCE_WAVE_PLAN_CHANGED")
    if len(packs)!=len(planned):
        raise ValueError("MISSING_SOURCE_WAVE")
    ids=set(initial)
    total=0
    for p,spec in zip(packs,planned):
        rows=validate(p)
        actual=[r["observanceId"] for r in rows]
        if (p["wave"]!=spec["wave"] or p["recordCount"]!=spec["recordCount"]
                or actual!=spec["sourceIDs"] or spec["localeTasks"]!=4*len(actual)
                or p["sourceCatalogVersion"]!=manifest["catalogVersion"]):
            raise ValueError("SOURCE_WAVE_MANIFEST_DRIFT")
        if any(rid in ids for rid in actual):
            raise ValueError("CROSS_WAVE_DUPLICATE_OR_FIRST_WAVE_OVERLAP")
        ids.update(actual)
        total+=len(actual)
    if (total!=manifest["remainingUntranslatedSourceIDs"]
            or total*4!=manifest["remainingLocaleTasks"]
            or len(initial)+total!=manifest["totalPreviouslyResearchedBilingualBacklog"]):
        raise ValueError("FUTURE_SOURCE_COUNTS_DRIFT")
    return total


def lane(batch,locale,model_path,out):
    rows=validate(batch)
    if locale not in TARGETS:
        raise ValueError("UNKNOWN_LOCALE")
    prior=load(out) if Path(out).exists() else {}
    if prior and (prior.get("schemaVersion")!=1
                  or prior.get("mode")!=MODE
                  or prior.get("wave")!=batch["wave"]
                  or prior.get("locale")!=locale
                  or prior.get("sourceMainSha")!=SOURCE_SHA
                  or prior.get("sourceCatalogVersion")!=batch["sourceCatalogVersion"]
                  or prior.get("publicationAuthorized") is not False
                  or prior.get("runtimePublished") is not False
                  or prior.get("humanCertified") is not False
                  or prior.get("sourceRecordCount")!=len(rows)
                  or not isinstance(prior.get("records"),list)):
        raise ValueError("UNTRUSTED_LOCALE_CHECKPOINT")
    by_id={x["observanceId"]:x for x in rows}
    done={}
    demoted=False
    for item in prior.get("records",[]):
        rid=item["observanceId"]
        if (rid not in by_id or rid in done
                or item.get("sourceSha256")!=by_id[rid]["researchInputSha256"]
                or item.get("locale")!=locale
                or item.get("runtimePublished") is not False
                or item.get("humanCertified") is not False
                or item.get("status") not in (QA,HOLD)):
            raise ValueError("CHECKPOINT_CHANGED_SOURCE")
        if rid in EXCLUDED_ANNIVERSARY_IDS and item.get("status")==QA:
            # Never carry a historical QA_PASS for an editorially excluded ID
            # into an incremental checkpoint, even when no model is invoked.
            item={**item,"status":HOLD,
                  "issues":["EDITORIAL_EXCLUDED_BIRTH_ANNIVERSARY"],
                  "translation":None}
            demoted=True
        if item.get("status")==QA:
            src=by_id[rid]["research"]["source"]["en"]
            translation=item.get("translation")
            structural=quality(src,translation,locale)
            semantic=semantic_outlier(src,translation,locale) if structural==QA else None
            if structural!=QA or semantic:
                # A formerly passing checkpoint can become invalid after a QA
                # rule is strengthened. Demote it before incremental retry;
                # never preserve a stale PASS or silently discard its evidence.
                item={**item,"status":HOLD,
                      "issues":[semantic or structural],
                      "translation":None}
                demoted=True
        done[rid]=item
    if demoted:
        # Persist the safety downgrade before model initialization, which can
        # fail (missing GGUF, interrupted runner, exhausted resources).
        save(out,{**prior,"records":[done[x] for x in sorted(done)]})
    todo=[r for r in rows if r["observanceId"] not in EXCLUDED_ANNIVERSARY_IDS
          and done.get(r["observanceId"],{}).get("status")!=QA]
    if todo:
        from llama_cpp import Llama
        model=Llama(model_path=str(model_path),n_ctx=4096,n_threads=4,n_gpu_layers=0,verbose=False)
    else:
        model=None
    signal.signal(signal.SIGINT,stop)
    signal.signal(signal.SIGTERM,stop)
    for row in todo:
        if STOP:
            break
        item=generate(model,row,locale,"NEW_SOURCE_WAVE_STRICT_ORIGIN_QA")
        done[row["observanceId"]]=item
        save(out,{
            "schemaVersion":1,"mode":MODE,
            "wave":batch["wave"],"locale":locale,
            "sourceMainSha":SOURCE_SHA,
            "sourceCatalogVersion":batch["sourceCatalogVersion"],
            "publicationAuthorized":False,"runtimePublished":False,
            "humanCertified":False,"sourceRecordCount":len(rows),
            "records":[done[x] for x in sorted(done)],
        })
        print("FUTURE_GOLD_QWEN",batch["wave"],locale,row["observanceId"],item["status"],flush=True)
    if not Path(out).exists():
        save(out,{
            "schemaVersion":1,"mode":MODE,"wave":batch["wave"],"locale":locale,
            "sourceMainSha":SOURCE_SHA,
            "sourceCatalogVersion":batch["sourceCatalogVersion"],
            "publicationAuthorized":False,"runtimePublished":False,
            "humanCertified":False,"sourceRecordCount":len(rows),
            "records":[],
        })
    return len(todo)


def reconcile(packs,manifest,first,folder,out):
    total=validate_cohorts(packs,manifest,first)
    output=Path(out)
    output.mkdir(parents=True,exist_ok=True)
    summary=[]
    all_origins=set()
    all_source_ids=set()
    for batch in packs:
        rows=validate(batch)
        source_by_id={r["observanceId"]:r for r in rows}
        all_source_ids.update(source_by_id)
        result={rid:{
            "observanceId":rid,
            "sourceSha256":row["researchInputSha256"],
            "sources":row["research"]["sourceUrls"],
            "locales":{},"runtimePublished":False,
        } for rid,row in source_by_id.items()}
        for locale in TARGETS:
            path=Path(folder)/f"wave{batch['wave']:02}_{locale}.json"
            if not path.exists():
                continue
            doc=load(path)
            if (doc.get("schemaVersion")!=1 or doc.get("mode")!=MODE
                    or doc.get("wave")!=batch["wave"] or doc.get("locale")!=locale
                    or doc.get("sourceMainSha")!=SOURCE_SHA
                    or doc.get("sourceCatalogVersion")!=batch["sourceCatalogVersion"]
                    or doc.get("publicationAuthorized") is not False
                    or doc.get("runtimePublished") is not False
                    or doc.get("humanCertified") is not False):
                raise ValueError("UNTRUSTED_FUTURE_QWEN_PACKET")
            seen=set()
            for item in doc["records"]:
                rid=item["observanceId"]
                if (rid not in source_by_id or rid in seen
                        or item.get("sourceSha256")!=source_by_id[rid]["researchInputSha256"]
                        or item.get("locale")!=locale
                        or item.get("runtimePublished") is not False
                        or item.get("humanCertified") is not False):
                    raise ValueError("FUTURE_QWEN_SOURCE_EVIDENCE_CHANGED")
                seen.add(rid)
                source=source_by_id[rid]["research"]["source"]["en"]
                verdict=quality(source,item.get("translation"),locale)
                if verdict==QA:
                    verdict=semantic_outlier(source,item["translation"],locale) or QA
                if rid in EXCLUDED_ANNIVERSARY_IDS:
                    verdict="EDITORIAL_EXCLUDED_BIRTH_ANNIVERSARY"
                if item["status"]!=QA and verdict==QA:
                    # A structurally valid draft is not a QA pass: retain an
                    # explicit HOLD reason instead of reporting an empty issue list.
                    verdict="HOLD_MODEL_CHECKPOINT_NOT_QA"
                if item["status"]==QA and verdict==QA:
                    origin=item["translation"]["origin"].strip().casefold()
                    if (locale,origin) in all_origins:
                        verdict="HOLD_DUPLICATE_HISTORICAL_ORIGIN"
                    else:
                        all_origins.add((locale,origin))
                result[rid]["locales"][locale]={
                    "status":QA if item["status"]==QA and verdict==QA else HOLD,
                    "translation":item["translation"] if item["status"]==QA and verdict==QA else None,
                    "issues":[] if verdict==QA else [verdict],
                }
        for row in result.values():
            if row["observanceId"] in EXCLUDED_ANNIVERSARY_IDS:
                for locale in TARGETS:
                    row["locales"][locale] = {"status": HOLD, "translation": None,
                                              "issues": ["EDITORIAL_EXCLUDED_BIRTH_ANNIVERSARY"]}
                row["editorialExcluded"] = True
            for locale in TARGETS:
                if locale not in row["locales"]:
                    row["locales"][locale]={"status":HOLD,"translation":None,
                                             "issues":["NO_MODEL_OUTPUT"]}
            row["pendingLocales"]=[
                locale for locale in TARGETS
                if row["locales"][locale]["status"]!=QA
            ]
        passing=sum(x["status"]==QA for row in result.values() for x in row["locales"].values())
        ready=sum(not row["pendingLocales"] for row in result.values())
        ledger={
            "schemaVersion":1,"mode":"GOLD_HISTORICAL_FUTURE_QWEN_REVIEW_ONLY",
            "wave":batch["wave"],"sourceMainSha":SOURCE_SHA,
            "sourceCatalogVersion":batch["sourceCatalogVersion"],
            "eligibleSourceIds":len(rows),"localePairsPassingIndependentQa":passing,
            "localePairsRemaining":len(rows)*4-passing,
            "fourLocaleReadyForEditorialReview":ready,
            "runtimePublished":False,"publicationAuthorized":False,"humanCertified":False,
            "records":[result[x] for x in sorted(result)],
        }
        save(output/f"gold_history_qwen_wave{batch['wave']:02}_hold.json",ledger)
        summary.append({"wave":batch["wave"],"sourceIds":len(rows),
                        "localePairsPassingIndependentQa":passing,
                        "remainingLocalePairs":len(rows)*4-passing,
                        "storiesReadyForEditorialReview":ready})
    excluded_ids = sorted(EXCLUDED_ANNIVERSARY_IDS.intersection(all_source_ids))
    eligible_count = total - len(excluded_ids)
    manifest_out={
        "schemaVersion":1,"mode":"GOLD_HISTORY_220_FUTURE_QWEN_QA_HOLD",
        "sourceMainSha":SOURCE_SHA,
        "sourceIds":total,"localeSlots":total*4,"waves":summary,
        "editorialExcludedSourceIds":excluded_ids,
        "editorialExcludedLocaleSlots":4*len(excluded_ids),
        "eligibleSourceIds":eligible_count,
        "eligibleLocaleSlots":eligible_count*4,
        "eligibleLocalePairsRemaining":eligible_count*4-sum(x["localePairsPassingIndependentQa"] for x in summary),
        "localePairsPassingIndependentQa":sum(x["localePairsPassingIndependentQa"] for x in summary),
        "localePairsRemaining":sum(x["remainingLocalePairs"] for x in summary),
        "publicationAuthorized":False,"runtimePublished":False,
        "humanCertified":False,"sourcePagesReverified":False,
    }
    save(output/"manifest.json",manifest_out)
    return manifest_out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    check=sub.add_parser("verify")
    check.add_argument("--packs",required=True)
    check.add_argument("--first",required=True)
    t=sub.add_parser("translate")
    for n in ("source","locale","model","out"):
        t.add_argument("--"+n,required=True)
    m=sub.add_parser("reconcile")
    for n in ("packs","first","packets","out"):
        m.add_argument("--"+n,required=True)
    args=parser.parse_args()
    if args.command=="translate":
        batch=load(args.source)
        print("FUTURE_SOURCE_WAVE_RUN",batch["wave"],args.locale,
              lane(batch,args.locale,args.model,args.out),flush=True)
    else:
        folder=Path(args.packs)
        manifest=load(folder/"manifest.json")
        packs=[load(folder/f"gold_source_wave{wave:02}.json") for wave in (2,3,4)]
        first=load(args.first)
        if args.command=="verify":
            print("FUTURE_SOURCE_WAVES_VERIFIED",validate_cohorts(packs,manifest,first))
        else:
            print("FUTURE_GOLD_HOLD_RECONCILED",
                  json.dumps(reconcile(packs,manifest,first,args.packets,args.out),sort_keys=True))


if __name__=="__main__":
    main()
