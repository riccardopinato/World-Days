#!/usr/bin/env python3
"""Real Qwen CPU-only source histories, disjoint waves 02-04, review only.

Input: 220 already researched EN/IT originals in a commit-pinned CI artifact.
Output: four-locale translation checkpoints and separate HOLD review ledgers.
Never adds/invents canonical days, facts, founders, or runtime publications.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from hashlib import sha1
from collections import Counter
from datetime import date
import re
import json
from pathlib import Path
from urllib.parse import urlsplit
import signal
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tool.fasttrack_qwen_gold_history import QA,HOLD,TARGETS,FIELDS,fingerprint,quality,load,save
from tool.qa_gold_history_review import semantic_outlier
from tool.repair_gold_history_semantic import generate
from tool.semantic_qa_adapter import text_fields

ROOT = Path(__file__).resolve().parents[1]

SOURCE_SHA = "0f343468d99d5f37f8741d9ee839d82189922769"
SOURCE_MODE = "WORLD_DAYS_GOLD_HISTORY_NEXT_SOURCE_ONLY_BATCH"
MODE = "WORLD_DAYS_GOLD_HISTORY_FUTURE_QWEN_HOLD_4_LOCALES"
EXCLUDED_ANNIVERSARY_IDS = frozenset({"kr-w10-admiral-yi-sun-sin-birthday-commemoration"})
STOP = False
FINAL_REVIEW_KEYS = ("editorialCloseout", "editorialResidualReview")
HOLD_REASSESSMENT = "editorialHoldReassessment"
REVIEW_FLAGS = ("publicationAuthorized", "runtimePublished",
                "runtimeRichEditorialApproved", "humanCertified")
LANGUAGES = frozenset(("en","it",*TARGETS))
RESIDUAL_DONOR_DIR = Path("data/editorial/published")


def excluded(rid):
    return rid in EXCLUDED_ANNIVERSARY_IDS or rid.endswith("-anniversary")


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


def review_pin(rows):
    """Stable witness for the complete ID -> (source, editorial decision) map."""
    return fingerprint({
        rid: [row["sourceSha256"]]
        + [row[key] for key in ("editorialReview","editorialFollowUp","editorialClosure",*FINAL_REVIEW_KEYS,HOLD_REASSESSMENT)
           if key in row]
        for rid,row in rows.items() if "editorialReview" in row or "editorialResidualReview" in row
    })


def locked(row, locale):
    # A HOLD dossier is protected too. Editorial work is never Qwen output.
    return row and (excluded(row["observanceId"]) or "editorialReview" in row
                    or "editorialResidualReview" in row or row["locales"][locale]["status"]==QA)


def _blob(data):
    return sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()


def review_chain(row):
    """Seal both the first review and any follow-up, not just its translated copy."""
    return fingerprint([row[key] for key in ("editorialReview","editorialFollowUp") if key in row])


def closeout_chain(row):
    """Fingerprint the Phase 8 evidence; the older review_chain stays frozen."""
    return fingerprint([row[key] for key in ("editorialReview","editorialFollowUp","editorialClosure")
                        if key in row])


def _check_closure(row, source, data, note=None, *, chain=None, prior_hold=None):
    """A proposal can bind an alternate source, never replace the frozen one."""
    rid=row["observanceId"]
    note=row["editorialClosure"] if note is None else note
    chain=review_chain(row) if chain is None else chain
    prior_hold=(row["editorialReview"]["decision"]=="HOLD"
                if prior_hold is None else prior_hold)
    refs=note.get("evidence")
    if (note.get("priorChainSha256")!=chain
            or note.get("sourceSha256")!=row["sourceSha256"]
            or note.get("verdict") not in ("CANDIDATE","HOLD")
            or any(note.get(k) is not False for k in (
                "publicationAuthorized","runtimePublished","runtimeRichEditorialApproved","humanCertified"))
            or not isinstance(refs,list) or not refs
            or not all(isinstance(u,str) and urlsplit(u).scheme=="https" and urlsplit(u).hostname
                       for u in refs)
            or not all(isinstance(note.get(k),str) and note[k].strip()
                       for k in ("category","disposition","reviewedHead","reviewedAt","reviewer"))):
        raise ValueError("INVALID_EDITORIAL_CLOSURE:"+rid)
    for block in data.values():
        if (not isinstance(block["facts"],list) or not 2<=len(block["facts"])<=5
                or not all(isinstance(s,str) and s.strip()
                           for s in [*(block[k] for k in FIELDS[:-1]),*block["facts"]])):
            raise ValueError("INCOMPLETE_EDITORIAL_CLOSURE:"+rid)
    effective={lang:data[lang] for lang in ("en","it")}
    changed=effective!=source["source"]
    if note["verdict"]=="CANDIDATE" and (
            changed or "sourcePatch" in note or "calendarProposal" in note
            or prior_hold):
        raise ValueError("UNRESOLVED_SOURCE_OR_CALENDAR:"+rid)
    if "calendarProposal" in note:
        # Informational only: nothing here alters the calendar generator.
        calendar=note["calendarProposal"]
        if (not isinstance(calendar,dict) or calendar.get("state")!="PROPOSAL_ONLY"
                or note["category"]!="CALENDAR" or not calendar.get("proposedCondition")
                or not isinstance(calendar.get("sourceRule"),dict)):
            raise ValueError("INVALID_CALENDAR_PROPOSAL:"+rid)
        for key in ("currentVectors","proposedVectors"):
            vectors=calendar.get(key)
            if not isinstance(vectors,dict) or set(vectors)!={"2026","2027","2028"}:
                raise ValueError("INVALID_CALENDAR_PROPOSAL:"+rid)
            for year,span in vectors.items():
                if key=="proposedVectors" and span==[]:
                    continue
                if (not isinstance(span,list) or len(span)!=2 or not all(
                        isinstance(d,str) and date.fromisoformat(d).year==int(year)
                        for d in span) or span[0]>span[1]):
                    raise ValueError("INVALID_CALENDAR_PROPOSAL:"+rid)
    elif note["category"]=="CALENDAR":
        raise ValueError("MISSING_CALENDAR_PROPOSAL:"+rid)
    if "sourcePatch" in note:
        patch=note["sourcePatch"]
        if (not isinstance(patch,dict)
                or set(patch)-{"sourceUrls","firstObservedYear","introducedYear","reviewedAt"}
                or patch.get("reviewedAt")!=note["reviewedAt"] or patch.get("sourceUrls")!=refs
                or any(v is not None and (type(v) is not int or v<1 or v>9999)
                       for k,v in patch.items() if k in ("firstObservedYear","introducedYear"))
                or note.get("proposedSourceSha256")!=fingerprint({**source,**patch,"source":effective})):
            raise ValueError("INVALID_SOURCE_PROPOSAL:"+rid)
    elif changed or "proposedSourceSha256" in note:
        raise ValueError("MISSING_SOURCE_PROPOSAL:"+rid)


def _donor(path, root, donors, rid):
    if (path.parent.as_posix() not in ("data/editorial/batches","data/editorial/published")
            or path.suffix!=".json"
            or (root/path).resolve().parent!=(root/path.parent).resolve()):
        raise ValueError("INVALID_EDITORIAL_DONOR_PATH")
    if path not in donors:
        blob=(root/path).read_bytes()
        rows=json.loads(blob)["records"]
        by_id={}
        for record in rows:
            key=record.get("observanceId",record.get("id"))
            if not isinstance(key,str) or key in by_id:
                raise ValueError("EDITORIAL_DONOR_NONUNIQUE_ID")
            by_id[key]=record
        donors[path]=(_blob(blob),by_id)
    sha,rows=donors[path]
    if rid not in rows:
        raise ValueError("EDITORIAL_DONOR_CHANGED:"+rid)
    return sha,rows[rid]


def _replay(data, proposal, rid, *, archived=False):
    patches=proposal.get("localeOverrides")
    if not isinstance(patches,dict) or any(
            lang not in LANGUAGES or not isinstance(patch,dict)
            or not patch or set(patch)-set(FIELDS) for lang,patch in patches.items()):
        raise ValueError("INVALID_EDITORIAL_LOCALE_OVERRIDES:"+rid)
    for lang,patch in patches.items():
        data.setdefault(lang,{}).update(patch)
    if (proposal.get("candidateSha256")!=fingerprint(data) or set(data)!=LANGUAGES
            or any(set(obj)!=set(FIELDS) for obj in data.values())
            or any(quality(data["en"],data[lang],lang)!=QA
                   or semantic_outlier(data["en"],data[lang],lang,archived=archived)
                   for lang in TARGETS)):
        raise ValueError("EDITORIAL_CANDIDATE_CHANGED:"+rid)


def _check_final_metadata(note, row, source_path, source_sha):
    if (not isinstance(note,dict)
            or note.get("sourceBatch")!=source_path
            or note.get("sourceBatchGitBlobSha")!=source_sha
            or note.get("qwenLocalesSha256")!=fingerprint(row["locales"])
            or note.get("recordFingerprint")!=fingerprint({k:v for k,v in row.items()
                                              if k not in (*FINAL_REVIEW_KEYS,HOLD_REASSESSMENT)})
            or not isinstance(note.get("reviewedHead"),str)
            or not re.fullmatch(r"[a-f0-9]{40}",note["reviewedHead"])
            or any(note.get(flag) is not False for flag in REVIEW_FLAGS)):
        raise ValueError("INVALID_FINAL_EDITORIAL_REVIEW:"+row["observanceId"])


def residual_base(row, source, note, root, donors):
    """Replay the exact F8 assembly order: original EN/IT, old Qwen, then donor."""
    rid=row["observanceId"]
    data=deepcopy(source["source"])
    for locale in TARGETS:
        if row["locales"][locale]["status"]==QA:
            data[locale]=deepcopy(row["locales"][locale]["translation"])
    donor=note.get("baseFile")
    if donor is not None:
        if not isinstance(donor,str) or Path(donor).parent!=RESIDUAL_DONOR_DIR:
            raise ValueError("INVALID_RESIDUAL_DONOR_PATH:"+rid)
        sha,record=_donor(Path(donor),root,donors,rid)
        original=record.get("sources",record.get("sourceUrls"))
        base_fields={l:text_fields(obj) for l,obj in record["locale"].items() if l in LANGUAGES}
        if (note.get("baseGitBlobSha")!=sha or original!=source["sourceUrls"]
                or any(base_fields.get(l)!=data[l] for l in ("en","it"))
                or any(l not in base_fields for l in row["pendingLocales"])):
            raise ValueError("RESIDUAL_DONOR_CHANGED:"+rid)
        for locale in row["pendingLocales"]:
            data[locale]=base_fields[locale]
    elif note.get("baseGitBlobSha") is not None:
        raise ValueError("UNEXPECTED_RESIDUAL_DONOR_SHA:"+rid)
    if note.get("baseFieldsSha256")!=fingerprint(data):
        raise ValueError("RESIDUAL_BASE_FIELDS_CHANGED:"+rid)
    return data


def _check_residual(row, source, source_path, source_sha, root, donors):
    rid=row["observanceId"]
    if excluded(rid) or "editorialReview" in row or "editorialCloseout" in row:
        raise ValueError("INVALID_RESIDUAL_COHORT:"+rid)
    note=row["editorialResidualReview"]
    _check_final_metadata(note,row,source_path,source_sha)
    data=residual_base(row,source,note,root,donors)
    _replay(data,note,rid)
    _check_closure(row,source,data,note,chain=note["recordFingerprint"],prior_hold=False)
    return data


def _check_review(row, source, source_path, source_sha, root, donors):
    rid=row["observanceId"]
    review=row["editorialReview"]
    decision=review.get("decision")
    if (excluded(rid)
            or decision not in ("EDITORIAL_CANDIDATE","REUSE_UNCHANGED","HOLD")
            or any(review.get(k) is not False for k in (
                "publicationAuthorized","runtimePublished","runtimeRichEditorialApproved","humanCertified"))
            or review.get("sourceBatch")!=source_path
            or review.get("sourceBatchGitBlobSha")!=source_sha
            or review.get("qwenLocalesSha256")!=fingerprint(row["locales"])
            or bool(review.get("evidence",{}).get("blockingIssue"))!=(decision=="HOLD")
            or review.get("qa",{}).get("certification")!="NOT_CERTIFIED"):
        raise ValueError("INVALID_EDITORIAL_REVIEW:"+rid)
    sha,record=_donor(Path(review["baseFile"]),root,donors,rid)
    if sha!=review.get("baseGitBlobSha"):
        raise ValueError("EDITORIAL_DONOR_CHANGED:"+rid)
    data={lang:text_fields(obj) for lang,obj in record["locale"].items() if lang in LANGUAGES}
    if (review.get("baseFieldsSha256")!=fingerprint(data)
            or any(data.get(lang)!=source["source"][lang] for lang in ("en","it"))):
        raise ValueError("EDITORIAL_ORIGINAL_CHANGED:"+rid)
    _replay(data,review,rid,archived=True)
    if "editorialFollowUp" in row:
        note=row["editorialFollowUp"]
        expected=("SOURCE_CONFLICT_RESOLVED_ADMISSION_HOLD" if decision=="HOLD"
                  else "CANDIDATE_FOR_ADMISSION_ONLY")
        if (note.get("priorReviewSha256")!=fingerprint(review)
                or note.get("status")!=expected
                or any(note.get(k) is not False for k in (
                    "publicationAuthorized","runtimePublished","humanCertified"))
                or ("localeOverrides" in note)!=(decision=="HOLD")):
            raise ValueError("INVALID_EDITORIAL_FOLLOW_UP:"+rid)
        if "localeOverrides" in note:
            _replay(data,note,rid,archived=True)
    if "editorialClosure" in row:
        closure=row["editorialClosure"]
        _replay(data,closure,rid,archived=True)
        _check_closure(row,source,data)
    if "editorialCloseout" in row:
        closeout=row["editorialCloseout"]
        _check_final_metadata(closeout,row,source_path,source_sha)
        if ("editorialClosure" not in row
                or closeout.get("baseFieldsSha256")!=fingerprint(data)):
            raise ValueError("INVALID_CLOSEOUT_PREDECESSOR:"+rid)
        _replay(data,closeout,rid)
        _check_closure(row,source,data,closeout,chain=closeout_chain(row),
                       prior_hold=closure["verdict"]=="HOLD")
    return data


def _check_hold_reassessment(row):
    """Review evidence may narrow a blocker; it does not change the HOLD."""
    rid=row["observanceId"]
    prior=next((row[k] for k in ("editorialResidualReview","editorialCloseout","editorialClosure") if k in row),None)
    review=row[HOLD_REASSESSMENT]
    keys={"reviewedHead","reviewedAt","verdict","category","basis","note","remainingBlocker",
          "sourceSha256","candidateSha256","priorRecordSha256","evidence",*REVIEW_FLAGS}
    previous=fingerprint({k:v for k,v in row.items() if k!=HOLD_REASSESSMENT})
    if (not prior or prior["verdict"]!="HOLD" or not isinstance(review,dict)
            or set(review)!=keys or review["verdict"]!="HOLD"
            or review["category"]!=prior["category"]
            or review["candidateSha256"]!=prior["candidateSha256"]
            or review["sourceSha256"]!=row["sourceSha256"]
            or review["priorRecordSha256"]!=previous
            or any(review[k] is not False for k in REVIEW_FLAGS)
            or any(not isinstance(review[k],str) or not review[k].strip()
                   for k in ("reviewedHead","reviewedAt","note","remainingBlocker"))
            or not re.fullmatch(r"[a-f0-9]{40}",review["reviewedHead"])
            or review["basis"] not in (
                "PRIMARY_PAGE_RECHECKED_FOR_NARROW_CLAIM",
                "PRIOR_PIN_PLUS_CURRENT_CANDIDATE_COMPARISON",
                "CLAIM_AND_PROVENANCE_RECONCILIATION_NO_RUNTIME")
            or not isinstance(review["evidence"],list) or not review["evidence"]
            or not all(isinstance(url,str) and urlsplit(url).scheme=="https" and urlsplit(url).hostname
                       for url in review["evidence"])):
        raise ValueError("INVALID_HOLD_REASSESSMENT:"+rid)


def protected_rows(batch, root):
    """Fail closed on stale or incomplete archives, before a model or a write."""
    wave=batch["wave"]
    source_path=f"data/editorial/batches/gold_history_source_wave{wave:02}.json"
    raw=(root/source_path).read_bytes()
    source_sha=_blob(raw)
    if json.loads(raw)!=batch:
        raise ValueError("ARCHIVED_SOURCE_CHANGED")
    source={r["observanceId"]:r for r in validate(batch)}
    doc=load(root/f"data/editorial/reviews/gold_history_qwen_wave{wave:02}_hold.json")
    pins=load(root/"reports/gold_history_future_02_04_qa.json")["editorialReviewPins"]
    rows={r["observanceId"]:r for r in doc["records"]}
    if (doc.get("schemaVersion")!=1 or doc.get("wave")!=wave
            or doc.get("mode")!="GOLD_HISTORICAL_FUTURE_QWEN_REVIEW_ONLY"
            or doc.get("sourceMainSha")!=SOURCE_SHA
            or doc.get("sourceCatalogVersion")!=batch["sourceCatalogVersion"]
            or any(doc.get(k) is not False for k in (
                "publicationAuthorized","runtimePublished","humanCertified"))
            or len(rows)!=len(doc["records"]) or rows.keys()!=source.keys()
            or pins.get(str(wave))!=review_pin(rows)):
        raise ValueError("ARCHIVED_LEDGER_OR_REVIEW_CHANGED")
    donors={}
    for rid,row in rows.items():
        original=source[rid]["research"]
        locales=row["locales"]
        if (row.get("runtimePublished") is not False
                or (any(key in row for key in ("editorialFollowUp","editorialClosure","editorialCloseout"))
                    and "editorialReview" not in row)
                or row.get("sourceSha256")!=source[rid]["researchInputSha256"]
                or row.get("sources")!=original["sourceUrls"]
                or set(locales)!=set(TARGETS)
                or sorted(row.get("pendingLocales",[]))!=sorted(l for l in TARGETS if locales[l]["status"]!=QA)):
            raise ValueError("ARCHIVED_RECORD_CHANGED:"+rid)
        for lang,item in locales.items():
            translation=item.get("translation")
            # The 4 historical exclusion cells use the older literal HOLD.
            # Accept that spelling only for this exact non-retryable shape.
            if (excluded(rid) and row.get("editorialExcluded") is True
                    and item=={"status":"HOLD","translation":None,
                               "issues":["EDITORIAL_EXCLUDED_BIRTH_ANNIVERSARY"]}):
                continue
            if item["status"]==HOLD and translation is None:
                continue
            if (item["status"]!=QA or excluded(rid)
                    or quality(original["source"]["en"],translation,lang)!=QA
                    or semantic_outlier(original["source"]["en"],translation,lang,archived=True)):
                raise ValueError("INVALID_ARCHIVED_QA:"+rid)
        if "editorialReview" in row:
            _check_review(row,original,source_path,source_sha,root,donors)
        if "editorialResidualReview" in row:
            _check_residual(row,original,source_path,source_sha,root,donors)
        if HOLD_REASSESSMENT in row:
            _check_hold_reassessment(row)
    return rows


def lane(batch,locale,model_path,out,*,archive=None):
    rows=validate(batch)
    if locale not in TARGETS:
        raise ValueError("UNKNOWN_LOCALE")
    history=protected_rows(batch,archive) if archive is not None else {}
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
        if excluded(rid) and item.get("status")==QA:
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
    todo=[r for r in rows if not excluded(r["observanceId"])
          and not locked(history.get(r["observanceId"]), locale)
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


def _emit(target, value, original):
    # Keep a no-op byte-identical; a CI copy-back must not reformat curated work.
    if original is None:
        return save(target,value)
    raw=original.read_bytes()
    if json.loads(raw)!=value:
        return save(target,value)
    if target.resolve()!=original.resolve():
        target.parent.mkdir(parents=True,exist_ok=True)
        tmp=target.with_name(target.name+".tmp")
        tmp.write_bytes(raw)
        tmp.replace(target)


def editorial_readiness(rows):
    """Report preparation separately from historical Qwen and runtime counts."""
    latest={}
    for rid,row in rows.items():
        for key in ("editorialResidualReview","editorialCloseout","editorialClosure"):
            if key in row:
                latest[rid]=row[key]
                break
    return {
        "closedOut":sum("editorialCloseout" in row for row in rows.values()),
        "residualReviewed":sum("editorialResidualReview" in row for row in rows.values()),
        "reviewed":len(latest),
        "candidates":sum(note["verdict"]=="CANDIDATE" for note in latest.values()),
        "hold":sum(note["verdict"]=="HOLD" for note in latest.values()),
        "admitted":0,
    }


def hold_reassessment_counts(rows):
    by_kind=Counter()
    for row in rows.values():
        if HOLD_REASSESSMENT in row:
            by_kind[row[HOLD_REASSESSMENT]["category"]]+=1
    return {"reviewed":sum(by_kind.values()),"categories":dict(by_kind),"admitted":0}


def reconcile(packs,manifest,first,folder,out,*,archive=None):
    total=validate_cohorts(packs,manifest,first)
    output=Path(out)
    # CLI reads committed ledgers: CI creates build/result in a clean checkout.
    # Do not let a low-level, packet-only fixture call replace a real ledger.
    if archive is None and any(output.glob("gold_history_qwen_wave*_hold.json")):
        raise ValueError("ARCHIVE_REQUIRED_BEFORE_REWRITE")
    pending_outputs={}
    pins={}
    history={}
    all_origins=set()
    if archive is not None:
        for batch in packs:
            saved=protected_rows(batch, archive)
            history.update(saved)
            pins[str(batch["wave"])]=review_pin(saved)
            for record in saved.values():
                for loc,item in record["locales"].items():
                    if item["status"]==QA:
                        key=(loc,item["translation"]["origin"].strip().casefold())
                        if key in all_origins:
                            raise ValueError("ARCHIVED_DUPLICATE_ORIGIN")
                        all_origins.add(key)
    summary=[]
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
        for rid in source_by_id:
            if rid in history:
                result[rid]=deepcopy(history[rid])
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
                if locked(history.get(rid), locale):
                    existing=history[rid]["locales"][locale]
                    if item["status"]==QA and (existing["status"]!=QA or
                            item.get("translation")!=existing["translation"]):
                        raise ValueError("PROTECTED_TRANSLATION_CONFLICT:"+rid)
                    continue
                source=source_by_id[rid]["research"]["source"]["en"]
                verdict=quality(source,item.get("translation"),locale)
                if verdict==QA:
                    verdict=semantic_outlier(source,item["translation"],locale) or QA
                if excluded(rid):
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
            if excluded(row["observanceId"]):
                if row.get("editorialExcluded") is True and row==history.get(row["observanceId"]):
                    continue
                for locale in TARGETS:
                    row["locales"][locale] = {"status": HOLD, "translation": None,
                                              "issues": ["EDITORIAL_EXCLUDED_BIRTH_ANNIVERSARY"]}
                row["editorialExcluded"] = True
            for locale in TARGETS:
                if locale not in row["locales"]:
                    row["locales"][locale]={"status":HOLD,"translation":None,
                                             "issues":["NO_MODEL_OUTPUT"]}
            # Preserve the order of historical HOLD reasons when unchanged.
            if row==history.get(row["observanceId"]):
                continue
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
        pending_outputs[output/f"gold_history_qwen_wave{batch['wave']:02}_hold.json"]=ledger
        summary.append({"wave":batch["wave"],"sourceIds":len(rows),
                        "localePairsPassingIndependentQa":passing,
                        "remainingLocalePairs":len(rows)*4-passing,
                        "storiesReadyForEditorialReview":ready})
    excluded_ids = sorted(rid for rid in all_source_ids if excluded(rid))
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
    if archive is not None:
        manifest_out["editorialReviewPins"]=pins
        archived_report=load(archive/"reports/gold_history_future_02_04_qa.json")
        manifest_out["countingNote"]=archived_report.get("countingNote","")
        counts=editorial_readiness(history)
        if counts["closedOut"] or counts["residualReviewed"] or "editorialReadiness" in archived_report:
            if archived_report.get("editorialReadiness")!=counts:
                raise ValueError("EDITORIAL_READINESS_COUNTS_DRIFT")
            manifest_out["editorialReadiness"]=counts
        reassessed=hold_reassessment_counts(history)
        if reassessed["reviewed"] or "editorialHoldReassessment" in archived_report:
            if archived_report.get("editorialHoldReassessment")!=reassessed:
                raise ValueError("HOLD_REASSESSMENT_COUNTS_DRIFT")
            manifest_out["editorialHoldReassessment"]=reassessed
    # Validate all waves before emitting anything, including wave 02.
    for target,ledger in pending_outputs.items():
        original=archive/"data/editorial/reviews"/target.name if archive is not None else None
        _emit(target,ledger,original)
    original=archive/"reports/gold_history_future_02_04_qa.json" if archive is not None else None
    _emit(output/"manifest.json",manifest_out,original)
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
              lane(batch,args.locale,args.model,args.out,archive=ROOT),flush=True)
    else:
        folder=Path(args.packs)
        manifest=load(folder/"manifest.json")
        packs=[load(folder/f"gold_source_wave{wave:02}.json") for wave in (2,3,4)]
        first=load(args.first)
        for batch in packs:
            # Both existing workflows copy these exact files back to the repo.
            n=batch["wave"]
            if ((folder/f"gold_source_wave{n:02}.json").read_bytes()!=
                    (ROOT/f"data/editorial/batches/gold_history_source_wave{n:02}.json").read_bytes()):
                raise ValueError("ARCHIVED_SOURCE_BLOB_CHANGED")
        if args.command=="verify":
            for batch in packs:
                protected_rows(batch,ROOT)
            print("FUTURE_SOURCE_WAVES_VERIFIED",validate_cohorts(packs,manifest,first))
        else:
            print("FUTURE_GOLD_HOLD_RECONCILED",
                  json.dumps(reconcile(packs,manifest,first,args.packets,args.out,archive=ROOT),sort_keys=True))


if __name__=="__main__":
    main()
