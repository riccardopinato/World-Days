#!/usr/bin/env python3
"""Fast Track IA: donor PR74 institutional batch review, never a publisher.

This inspects *supplied* claims and date vectors; it does not fetch or certify
external evidence. Generated research stays on HOLD for independent review.
"""
import argparse,json,re,unicodedata
from collections import defaultdict
from datetime import date,timedelta
from pathlib import Path
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
LOCALES={"en","it","es","fr","de","pt"}
PRIMARY={"PRIMARY_ORIGINATOR","OFFICIAL_GOVERNMENT"}
KINDS={"FIXED_DATE","NTH_WEEKDAY","LAST_WEEKDAY"}

def normalized(value):
    """Unicode-safe case/accent-insensitive duplicate key for catalog aliases."""
    if not isinstance(value, str):
        return ""
    folded = unicodedata.normalize("NFKD", value.casefold())
    return "".join(ch for ch in folded if ch.isalnum() and not unicodedata.combining(ch))
def day(rule,year):
    m=rule["month"];kind=rule["kind"]
    if kind in ("NTH_WEEKDAY", "LAST_WEEKDAY") and not 1 <= rule.get("weekday", 0) <= 7:
        raise ValueError("weekday must be ISO 1..7")
    if kind=="FIXED_DATE":return date(year,m,rule["day"]).isoformat()
    if kind=="NTH_WEEKDAY":
        d=date(year,m,1)
        if not 1 <= rule.get("occurrence", 0) <= 5:
            raise ValueError("week ordinal must be 1..5")
        result=d+timedelta(days=(rule["weekday"]-d.isoweekday())%7+7*(rule["occurrence"]-1))
        if result.month != m:
            raise ValueError("requested weekday ordinal does not exist")
        return result.isoformat()
    if kind=="LAST_WEEKDAY":
        d=(date(year+1,1,1) if m==12 else date(year,m+1,1))-timedelta(days=1)
        while d.isoweekday()!=rule["weekday"]:d-=timedelta(days=1)
        return d.isoformat()
    raise ValueError("unsupported recurrence")
def inspect(batch,canonical,market_codes):
    if (batch.get("schemaVersion") != 1
            or not isinstance(batch.get("records"), list)
            or len(batch["records"]) > 50
            or batch.get("count") != len(batch["records"])
            or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", str(batch.get("batchId", "")))):
        raise ValueError("invalid batch schema, count or ID (0..50 records)")
    if any(not isinstance(row, dict) for row in batch["records"]):
        raise ValueError("each intake row must be an object")
    existing_ids={r["id"] for r in canonical}
    existing_names={normalized(s) for r in canonical for s in [r["canonicalTitleEn"],*r.get("aliases",[])] if s}
    seen=set();rows=[]
    # Count owners across the WHOLE batch to catch title/alias collisions
    # regardless of record ordering, including future rows.
    name_owners=defaultdict(set)
    for i, record in enumerate(batch["records"]):
        safe_aliases = record.get("aliases") if isinstance(record.get("aliases"), list) else []
        for label in [record.get("canonicalTitleEn"), *safe_aliases]:
            key=normalized(label)
            if key:
                name_owners[key].add(i)
    primary_hosts={urlsplit(s["url"]).hostname for r in canonical for s in r.get("sources",[]) if s.get("tier")=="A_PRIMARY"}
    for r in batch["records"]:
        issues=[];rid=r.get("id","");title=r.get("canonicalTitleEn","")
        if not isinstance(rid,str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",rid):
            issues.append("BAD_ID")
            rid = rid if isinstance(rid, str) else str(rid)
        if rid in existing_ids or rid in seen:issues.append("DUPLICATE_ID")
        seen.add(rid)
        aliases = r.get("aliases", [])
        if not isinstance(aliases, list) or not all(isinstance(a, str) for a in aliases):
            issues.append("BAD_ALIASES")
            aliases = []
        if (not normalized(title) or normalized(title) in existing_names
                or len(name_owners.get(normalized(title), ()))>1):
            issues.append("TITLE_OR_ALIAS_COLLISION")
        if any(
                not normalized(alias) or normalized(alias) in existing_names
                or len(name_owners.get(normalized(alias), ()))>1
                for alias in aliases
        ):
            issues.append("ALIAS_COLLISION")
        authority=r.get("authority")
        if not isinstance(authority,dict):
            issues.append("AUTHORITY_METADATA_MISSING")
            authority={}
        if not all(isinstance(authority.get(k),str) and authority[k].strip() for k in ("name","type","officiality")):
            issues.append("AUTHORITY_METADATA_MISSING")
        if (not isinstance(authority.get("officiality"),str) or authority["officiality"] not in {"OFFICIAL_UN","OFFICIAL_UNESCO","OFFICIAL_UN_AGENCY","OFFICIAL_WHO","OFFICIAL_INSTITUTIONAL","RECOGNIZED_INSTITUTIONAL"}):
            issues.append("AUTHORITY_CLASS_UNSUPPORTED")
        categories=r.get("categories")
        if categories and (not isinstance(categories, list) or
                not all(isinstance(c, str) for c in categories) or
                not set(categories).issubset({"PLANET","HEALTH","PEOPLE","LEARNING","CULTURE","FOOD","FUTURE","COMMUNITY"})):
            issues.append("BAD_SEMANTIC_CATEGORY")
        visual=r.get("visualKey")
        if visual and (not isinstance(visual, str) or
                visual not in {"planet","health","people","learning","culture","food","future","community"}):
            issues.append("BAD_VISUAL_CATEGORY")
        reviewed_on=r.get("sourceReviewedOn")
        try:
            if not isinstance(reviewed_on,str):
                raise ValueError("review date must be text")
            date.fromisoformat(reviewed_on)
        except (ValueError,TypeError):
            issues.append("SOURCE_REVIEW_DATE_MISSING")
        if r.get("scope")=="NATIONAL":
            country = r.get("country")
            if not isinstance(country, str) or country not in market_codes:issues.append("UNSUPPORTED_COUNTRY")
        elif r.get("scope")!="GLOBAL" or r.get("country") not in (None,""):issues.append("BAD_SCOPE")
        t=r.get("localizedTitles")
        if (not isinstance(t, dict) or set(t)!=LOCALES
                or not isinstance(title, str) or t.get("en")!=title
                or not all(isinstance(x, str) and x.strip() for x in t.values())):
            issues.append("MISSING_LOCALES")
        try:
            rule,=r["recurrenceRules"]
            if rule["kind"] not in KINDS:raise ValueError("kind")
            dates={str(y):day(rule,y) for y in (2026,2027,2028)}
        except (KeyError,ValueError,TypeError,AssertionError):
            dates={};issues.append("INVALID_ANNUAL_RULE")
        if dates!=r.get("dateVectors"):issues.append("YEAR_VECTORS_NOT_VERIFIED")
        origins=defaultdict(set);urls=set();conflict=False
        attestations=r.get("attestations")
        if not isinstance(attestations, list):
            issues.append("BAD_SOURCE_EVIDENCE")
            attestations=[]
        for a in attestations:
            try:
                u=urlsplit(a["url"])
                assert u.scheme=="https" and u.hostname and a["url"] not in urls
                urls.add(a["url"])
                assert a["publisher"] and len(a["originId"])>5 and len(a["eventExcerpt"])>=8
                assert a["sourceClass"] in PRIMARY|{"REPUTABLE_INDEPENDENT","SECONDARY_REPOST"}
                if a["sourceClass"] in PRIMARY and u.hostname not in primary_hosts:
                    issues.append("PRIMARY_HOST_NOT_IN_EXISTING_TRUSTED_CATALOG")
                assert date.fromisoformat(a["reportedDate"]).year==2026
                origins[a["originId"]].add(a["sourceClass"])
                if dates and a["reportedDate"]!=dates["2026"]:conflict=True
            except (KeyError,AssertionError,ValueError,TypeError):
                issues.append("BAD_SOURCE_EVIDENCE")
        first_party=sum(bool(v&PRIMARY) for v in origins.values())
        if first_party<1:issues.append("PRIMARY_ORIGINATOR_MISSING")
        if conflict:issues.append("CONTRADICTORY_DATE")
        annual_url=r.get("annualRuleEvidenceUrl")
        if not isinstance(annual_url,str) or not annual_url.startswith("https://"):
            issues.append("ANNUAL_RULE_UNSUPPORTED")
        introduced_url=r.get("introducedYearSource")
        if r.get("introducedYear") is not None and (
                not isinstance(introduced_url,str) or not introduced_url.startswith("https://")):
            issues.append("INTRODUCED_YEAR_UNSOURCED")
        identity_url=r.get("identityEvidenceUrl")
        if (r.get("identityReviewed") is not True or
                not isinstance(identity_url,str) or not identity_url.startswith("https://")):
            issues.append("IDENTITY_REVIEW_PENDING")
        # Editorial approval in an AI-supplied JSON is merely an UNVERIFIED
        # assertion. Do not treat it as human consent, and never write to the
        # automatically imported or approved catalog directory.
        approval=r.get("editorialApproval")
        approval=approval if isinstance(approval,dict) else {}
        claims_approval=(approval.get("status")=="QUALIFIED_APPROVED"
                         and bool(approval.get("reviewer"))
                         and str(approval.get("evidenceUrl","")).startswith("https://"))
        issues=sorted(set(issues))
        rows.append({"id":rid,"title":title,
                     "status":"RESEARCH_REVIEWABLE" if not issues else "BLOCKED",
                     "blockers":issues,"pages":len(urls),"documentOrigins":len(origins),
                     "primaryOrigins":first_party,"dateVectors":dates,
                     "editorialApprovalClaimedNotVerified":claims_approval,
                     "runtimePublished":False,"humanCertified":False})
    reviewable=sum(r["status"]=="RESEARCH_REVIEWABLE" for r in rows)
    return {"schemaVersion":1,"mode":"WORLD_DAYS_FASTTRACK_INSTITUTIONAL_RESEARCH_ONLY",
            "batchId":batch["batchId"],"recordCount":len(rows),
            "researchReviewable":reviewable,"blocked":len(rows)-reviewable,
            "publicationAuthorized":False,"humanCertified":False,
            "runtimeChanged":False,"records":rows,
            "disclaimer":"All sources and approvals are unverified input claims. Source reviewable != official, human approved or runtime published."}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",type=Path,required=True)
    p.add_argument("--report",type=Path,default=ROOT/"reports/bulk_intake_report.json")
    args=p.parse_args()
    batch=json.loads(args.input.read_text(encoding="utf-8"))
    catalog_path=ROOT/"assets/data/official_core.json"
    if not catalog_path.is_file():
        raise SystemExit("Missing generated catalog: run python3 tool/build_dataset.py first")
    source=json.loads(catalog_path.read_text(encoding="utf-8"))
    existing_codes=set(re.findall(r"MarketOption\('([A-Z]{2})'",(ROOT/"lib/core/market_options.dart").read_text(encoding="utf-8")))
    report=inspect(batch,source["records"],existing_codes)
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("FASTTRACK_INSTITUTIONAL_INTAKE_RESEARCH_ONLY",json.dumps({
        "records":report["recordCount"],"reviewable":report["researchReviewable"],
        "blocked":report["blocked"],"publicationAuthorized":False
    },sort_keys=True))
if __name__=="__main__":main()
