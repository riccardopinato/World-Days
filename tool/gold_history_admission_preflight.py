#!/usr/bin/env python3
"""Read-only, source-locked staging. This module has no admission or write entrypoint."""
from collections import Counter
import hashlib
import re
from pathlib import Path
from urllib.parse import urlsplit

from tool import fasttrack_qwen_future_waves as ft

PUBLIC_GATES = ("STACK_BASE_DRAFT_DECISION", "SOURCE_AND_RIGHTS_ADMISSION_DECISION")
IDENTITY = ("id", "scope", "countries", "periodKind", "recurrenceRules", "authority",
            "introducedYear", "introducedYearSource")


def _unique(items, field):
    out={}
    for item in items:
        key=item[field]
        if not isinstance(key,str) or not key or key in out:
            raise ValueError(f"INVALID_OR_DUPLICATE_ID:{field}:{key}")
        out[key]=item
    return out


def _fits_source_preview(data):
    """Match the current preview loader's content shape; never bypass it."""
    return isinstance(data,dict) and set(data)==ft.LANGUAGES and all(
        isinstance(v,dict) and set(v)==set(ft.FIELDS)
        and all(isinstance(v[k],str) and len(v[k].strip())>(18 if k=="heading" else 40)
            for k in ("heading","origin","promoter","purpose"))
        and isinstance(v["facts"],list) and 2<=len(v["facts"])<=5
        and all(isinstance(x,str) and len(x.strip())>=25 for x in v["facts"])
        for v in data.values()
    )


def candidate_gate(row, note, data, source, before, now, prior):
    """Reject editorial / canonical drift before giving a staging receipt."""
    rid=row["observanceId"]
    if ft.excluded(rid):
        return "EDITORIAL_EXCLUSION"
    if note.get("verdict")!="CANDIDATE" or ft.HOLD_REASSESSMENT in row:
        return "HOLD"
    if any(note.get(k) is not False for k in ft.REVIEW_FLAGS):
        raise ValueError("UNEXPECTED_ADMISSION_FLAG:"+rid)
    if "sourcePatch" in note or "calendarProposal" in note:
        return "UNRESOLVED_SOURCE_OR_CALENDAR"
    if (source.get("id")!=rid or ft.fingerprint(source)!=row["sourceSha256"]
            or ft.fingerprint(data)!=note.get("candidateSha256")
            or any(data.get(l)!=source["source"][l] for l in ("en","it"))):
        return "FROZEN_SOURCE_OR_CANDIDATE_CHANGED"
    if not before or not now or any(k not in before or k not in now or before[k]!=now[k]
                                   for k in IDENTITY if k not in ("introducedYear","introducedYearSource")):
        return "CANONICAL_IDENTITY_OR_RECURRENCE_CHANGED"
    if any(before.get(k)!=now.get(k) for k in ("introducedYear","introducedYearSource")):
        return "CANONICAL_HISTORICAL_ANCHOR_CHANGED"
    if prior.get("sourceSixLocalePreviewQualified") is True or prior.get("runtimeRichEditorialApproved") is True:
        return "ALREADY_IN_RUNTIME_PREVIEW"
    p=prior.get("primaryResearch") or {}
    if (prior.get("observanceId")!=rid or p.get("sourceUrls")!=source["sourceUrls"]
            or any(p.get("locale",{}).get(l)!=data[l] for l in ("en","it"))
            or any(p.get(k)!=source.get(k) for k in ("introducedYear","firstObservedYear"))
            or (now.get("introducedYear") is not None
                and now["introducedYear"]!=source["introducedYear"])):
        return "ORIGIN_RESEARCH_WITNESS_CHANGED"
    if not _fits_source_preview(data):
        return "PREVIEW_LOCALE_SHAPE"
    if (not note["evidence"] or not all(urlsplit(s).scheme=="https" and urlsplit(s).hostname for s in note["evidence"])
            or any(ft.quality(data["en"],data[l],l)!=ft.QA
                   or ft.semantic_outlier(data["en"],data[l],l) for l in ft.TARGETS)):
        return "MISSING_EVIDENCE_OR_LANGUAGE_QA"
    return None


def prepare(root: Path, frozen_catalog: Path, current_catalog: Path, current_index: Path, *, stack_base: str):
    """Return a blocked manifest, auditable preflight report, and private fixture records."""
    origins=ft.load(current_index)
    old=ft.load(frozen_catalog)
    new=ft.load(current_catalog)
    if (origins["datasetVersion"]!=new["datasetVersion"]
            or not isinstance(stack_base,str) or not re.fullmatch(r"[a-f0-9]{40}",stack_base)):
        raise ValueError("UNBOUND_CATALOG_OR_STACK")
    before=_unique(old["records"],"id")
    now=_unique(new["records"],"id")
    prior=_unique(origins["records"],"observanceId")
    if set(now)!=set(prior):
        raise ValueError("CATALOG_ORIGIN_INDEX_ID_SET_CHANGED")
    receipts={};drafts={};excluded={}
    seen=set()
    by_loc={l:set()for l in ft.LANGUAGES}
    ready=Counter()
    for wave in (2,3,4):
        source_file=f"data/editorial/batches/gold_history_source_wave{wave:02}.json"
        source_raw=(root/source_file).read_bytes()
        source_blob=ft._blob(source_raw)
        batch=ft.load(root/source_file)
        sources=_unique(batch["records"],"observanceId")
        rows=ft.protected_rows(batch,root)
        ledger=f"data/editorial/reviews/gold_history_qwen_wave{wave:02}_hold.json"
        ledger_blob=ft._blob((root/ledger).read_bytes())
        donors={}
        for rid,row in rows.items():
            if rid in seen:
                raise ValueError("CROSS_WAVE_ADMISSION_DUPLICATE:"+rid)
            seen.add(rid)
            if ft.excluded(rid):
                excluded[rid]="EDITORIAL_EXCLUSION"
                continue
            key=next(k for k in ("editorialResidualReview","editorialCloseout","editorialClosure") if k in row)
            note=row[key]
            if note["verdict"]=="HOLD":
                excluded[rid]="HOLD"
                continue
            src=sources[rid]["research"]
            builder=ft._check_residual if key=="editorialResidualReview" else ft._check_review
            data=builder(row,src,source_file,source_blob,root,donors)
            result=candidate_gate(row,note,data,src,before.get(rid),now.get(rid),prior.get(rid,{}))
            if result:
                excluded[rid]=result
                continue
            for lang,text in data.items():
                key=text["origin"].strip().casefold()
                if key in by_loc[lang]:
                    raise ValueError("DUPLICATED_ADMISSION_ORIGIN:"+rid+":"+lang)
                by_loc[lang].add(key)
            ready[wave]+=1
            receipts[rid]={
                "wave":wave,"sourceBatch":source_file,"sourceBatchGitBlobSha":source_blob,
                "reviewLedger":ledger,"reviewLedgerGitBlobSha":ledger_blob,
                "sourceSha256":row["sourceSha256"],"candidateSha256":note["candidateSha256"],
                "canonicalIdentitySha256":ft.fingerprint({k:now[rid].get(k) for k in IDENTITY}),
                "evidence":note["evidence"],"evidenceBasis":"REUSED_PINNED_EDITORIAL_REVIEW_NOT_LIVE_OR_RIGHTS_CLEARANCE",
                "state":"TECHNICAL_PREFLIGHT_ONLY",
            }
            drafts[rid]={"observanceId":rid,"sources":src["sourceUrls"],"introducedYear":src["introducedYear"],
                         "firstObservedYear":src["firstObservedYear"],"locale":data}
    manifest={"schemaVersion":1,"mode":"GOLD_HISTORY_ADMISSION_STAGING_ONLY",
              "stackBase":stack_base,"pendingGates":list(PUBLIC_GATES),"records":[],
              "admitted":0,"publicationAuthorized":False,"runtimePublished":False,
              "runtimeRichEditorialApproved":False,"humanCertified":False}
    report={"schemaVersion":1,"mode":"GOLD_HISTORY_ADMISSION_TECHNICAL_PREFLIGHT_NOT_ADMISSION",
            "stackBase":stack_base,"catalogGitDataSha256":hashlib.sha256(current_catalog.read_bytes()).hexdigest(),
            "comparedSourceCatalogSha256":hashlib.sha256(frozen_catalog.read_bytes()).hexdigest(),
            "checked":len(seen),"technicallyPrepared":len(drafts),"waves":dict(sorted(ready.items())),
            "dispositionsNotInTechnicalPreview":dict(Counter(excluded.values())),
            "report":receipts,"exclusions":excluded,"admitted":0,"runtimePublished":False}
    return manifest,report,drafts
