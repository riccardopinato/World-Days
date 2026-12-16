#!/usr/bin/env python3
"""Independent audit of Qwen historical translations, no runtime admission.

Runs on exact 100 approved EN/IT source dossiers plus the generated four-locale
review ledger. Never mistakes structurally passing AI output for a published day.
"""
import argparse
from collections import Counter
import json
import re
from pathlib import Path
import sys
# Support both CLI execution (python tool/qa_...py) and package imports in tests.
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tool.fasttrack_qwen_gold_history import validate,quality,QA,TARGETS,HOLD,SOURCE_SHA,SOURCE_VERSION
from tool.gold_history_source_successor import KEY as SUCCESSOR_KEY, verify as verify_successor

# Conservative, deterministic outlier detection for source-named bodies and
# copied Italian/English fragments. These checks do NOT certify translation
# equivalence; suspicious results stay in HOLD for targeted semantic review.
COMMON_TRANSLATED_ACRONYMS = frozenset({
    "ONU", "OMS", "OIT", "UNIDO", "UNESCO", "UNICEF", "UNHCR",
    "FAO", "NATO", "OTAN", "ONG", "UE", "OAU", "OUA", "UA",
    "EU", "UN", "WHO", "ILO", "UNEP", "OECD", "OCDE",
})
LANGUAGE_LEAK = {
    "fr": re.compile(r"\b(?:Organizzazione|Assemblea|manifatture|sviluppo|"
                     r"industrializzazione|fondatore|sottolinea|avvenne|istituì|"
                     r"proclamò|dichiarò|stabilì|affermò|venne|risoluzione|"
                     r"documenti|conferenza\s+internazionale|fu\s+(?:istituit[ao]|adottat[ao]|celebrat[ao])|"
                     r"gennaio|febbraio|marzo|aprile|giugno|luglio|agosto|"
                     r"settembre|ottobre|dicembre|la\s+hope)\b",re.I),
    "es": re.compile(r"\b(?:Organizzazione|Assemblea|manifatture|"
                     r"Encoura|sottolinea|felicità|l'industrializzazione)\b",re.I),
    "pt": re.compile(r"\b(?:Organizzazione|Assemblea|manifatture|"
                     r"sottolinea|Encoura)\b",re.I),
    "de": re.compile(r"\b(?:Organizzazione|Assemblea|manifatture|"
                     r"sottolinea|Encoura|Weltwissenschaftsday|aprobierten|aufbausen)\b",re.I),
}
# Deliberately narrow: English prose, not names of institutions, campaigns
# or quoted documents appearing inside an otherwise translated paragraph.
SPANISH_ENGLISH_PROSE = re.compile(
    r"\bthe\s+(?:(?:founding|official|original|primary)\s+)?"
    r"(?:institutional\s+)?(?:sources?|documents?)\s+"
    r"(?:reviewed\s+)?(?:do(?:es)?\s+not|establish(?:es)?|"
    r"identif(?:y|ies)|confirm(?:s)?|provide(?:s)?|point(?:s)?)\b",
    re.I,
)
ENGLISH_PROSE_WORDS = frozenset({
    "against","and","been","before","behind","by","does","during","for",
    "from","had","has","in","is","its","not","of","on","that","the","their",
    "through","to","was","were","which","with",
})
SENTENCE_BREAK = re.compile(r"(?<=[.!?])\s+")
ENGLISH_WORD = re.compile(r"[a-z]+")


def _source_sentences(block):
    """Match substantial complete copied prose, not shorter shared names."""
    for k in ("origin","promoter","purpose","facts"):
        paragraphs=block[k] if k=="facts" else [block[k]]
        for paragraph in paragraphs:
            for fragment in SENTENCE_BREAK.split(paragraph.strip()):
                normalized=" ".join(fragment.casefold().split())
                words=ENGLISH_WORD.findall(normalized)
                if (normalized.endswith((".","!","?")) and len(words)>=8
                        and len(ENGLISH_PROSE_WORDS.intersection(words))>=3):
                    yield normalized


SPANISH_DROWNING_MISTRANSLATION = re.compile(
    r"\b(?:prevenci[oó]n\s+del\s+dolor|hacinamiento)\b",re.I,
)
LOCALIZED_HEALTH_ACRONYMS = {
    "es": {"VIH":"HIV", "ONUSIDA":"UNAIDS"},
    "fr": {"VIH":"HIV", "ONUSIDA":"UNAIDS"},
    "pt": {"VIH":"HIV", "ONUSIDA":"UNAIDS"},
}

# NOTE: String escaped regexes are deliberately tested on representative real
# Qwen contamination samples; avoid turning this into a universal translation
# certification claim.


ORIGINAL_ASSEMBLY_TRANSLATIONS={
    "es":re.compile(r"\basamblea\s+general\b",re.I),
    "fr":re.compile(r"\bassemblée\s+générale\b",re.I),
    "de":re.compile(r"\bgeneralversammlung\b",re.I),
    "pt":re.compile(r"\bassembleia\s+geral\b",re.I),
}


def semantic_outlier(english, translated, locale, *, archived=False):
    """Historic replays use their original tests, not a new QA decision."""
    original = " ".join(
        english[key] if key != "facts" else " ".join(english[key])
        for key in ("heading", "origin", "promoter", "purpose", "facts")
    )
    target = " ".join(
        translated[key] if key != "facts" else " ".join(translated[key])
        for key in ("heading", "origin", "promoter", "purpose", "facts")
    )
    if LANGUAGE_LEAK[locale].search(target):
        return "HOLD_CROSS_LANGUAGE_CONTAMINATION"
    if not archived and locale=="es":
        if (SPANISH_ENGLISH_PROSE.search(target)
                or set(_source_sentences(english)).intersection(_source_sentences(translated))):
            return "HOLD_CROSS_LANGUAGE_CONTAMINATION"
        if ("world drowning prevention day" in original.casefold()
                and SPANISH_DROWNING_MISTRANSLATION.search(target)):
            return "HOLD_DROWNING_MEANING_CHANGED"
    # A translated commemoration must not turn its original founding
    # General Assembly into a Secretary-General or a General Conference.
    if "General Assembly" in english["promoter"] and not (
            ORIGINAL_ASSEMBLY_TRANSLATIONS[locale].search(translated["promoter"])):
        return "HOLD_ORIGINAL_FOUNDING_BODY_MISMATCH"
    # Preserve UN institutional meaning across fields, not just promoter.
    # These are high-confidence review flags, not automatic correction.
    if ("General Assembly" in original
            and not re.search(r"Secretary.General|General Secretary", original, re.I)):
        conflicting_bodies = {
            "de": r"\b(?:Generalkommission|Generalsekretär(?:in)?)\b",
            "es": r"\b(?:comisión general|secretari[oa] general)\b",
            "fr": r"\b(?:commission générale|secrétaire général(?:e)?)\b",
            "pt": r"\b(?:comissão geral|secretári[oa]\s*-?\s*geral)\b",
        }
        if re.search(conflicting_bodies[locale], target, re.I):
            return "HOLD_CONFLICTING_FOUNDING_BODY"
    # New uppercase initialisms are not created merely by translating a
    # historical organization, except a small explicit localization set.
    known = set(re.findall(r"(?<![A-Z])[A-Z]{3,}(?![A-Z])", original))
    introduced = set(re.findall(r"(?<![A-Z])[A-Z]{3,}(?![A-Z])", target))
    # Localized abbreviations are meaningful only when the corresponding
    # specific entity occurs in the source.
    aliases = {local for local,source in LOCALIZED_HEALTH_ACRONYMS.get(locale,{}).items()
               if not archived and source in known}
    unknown = introduced - known - COMMON_TRANSLATED_ACRONYMS - aliases
    if unknown:
        return "HOLD_UNSUPPORTED_NEW_INSTITUTION_ACRONYM"
    return None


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
 # Check successor scope before the shared archival anniversary handling.
 for entry in entries:
  if SUCCESSOR_KEY in entry and entry["observanceId"].endswith("-anniversary"):
   raise ValueError("EXCLUDED_ANNIVERSARY_SOURCE_SUCCESSOR:"+entry["observanceId"])
 ready=0
 pair_count=0
 per_locale=Counter()
 issues=Counter()
 details=[]
 successor_pairs=0
 split_witness_ids=0
 dedupe={}
 # Stable traversal prevents input ledger order from changing which duplicated
 # historical paragraph receives provisional QA credit.
 for row in sorted(entries,key=lambda item:item["observanceId"]):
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
  # Explicitly excluded anniversaries remain in the immutable 100-ID source
  # ledger for auditability, but can never count as editorial QA passes.
  # Do not silently drop IDs or change the source fingerprint.
  if rid.endswith("-anniversary"):
   for loc in TARGETS:
    flags[loc]=False
    errors.append(loc+":EXCLUDED_ANNIVERSARY")
    issues["EXCLUDED_ANNIVERSARY"]+=1
   details.append({"observanceId":rid,"fourLocaleReadyForSemanticReview":False,
    "completeTargetLocales":[],"remainingTargetLocales":list(TARGETS),
    "issues":errors,"sourceReviewDate":research["reviewedAt"],
    "publicationAuthorized":False})
   continue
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
   semantic_issue=semantic_outlier(research["source"]["en"],result,loc)
   if semantic_issue:
    flags[loc]=False;errors.append(loc+":"+semantic_issue);issues[semantic_issue]+=1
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
  if SUCCESSOR_KEY in row:
   receipt=verify_successor(row,original,details[-1]["remainingTargetLocales"],semantic_outlier)
   details[-1]["sourceSuccessorReviewOnly"]=receipt
   successor_pairs+=len(receipt["successorTargetLocales"])
   split_witness_ids+=1
 if review["fourLocaleReadyIds"]!=sum(
      all(x["locales"].get(loc,{}).get("status")==QA for loc in TARGETS)
      for x in entries):
  raise ValueError("generated readiness counter doesn't match locale flags")
 if pair_count>review["localePairsPassingQa"]:
  raise ValueError("independent QA cannot add model-passing records")
 result={"schemaVersion":1,"mode":"WORLD_DAYS_GOLD_HISTORY_100_INDEPENDENT_QA_HOLD",
  "sourceMainSha":SOURCE_SHA,"sourceCatalogVersion":SOURCE_VERSION,
  "sourceIds":100,"totalLocalePairs":400,
  "localePairsPassingIndependentQa":pair_count,
  "fourLocaleReadyForSemanticReview":ready,
  "remainingLocalePairs":400-pair_count,
  "perLocalePassing":dict(per_locale),"issues":dict(issues),
  "semanticTranslationIndependentlyCertified":False,
  "historicalInstitutionsHumanVerified":False,
  "publicationAuthorized":False,"humanCertified":False,
  "runtimePublished":False,"records":sorted(details,key=lambda x:x["observanceId"])}
 if successor_pairs:
  eligible=400-issues["EXCLUDED_ANNIVERSARY"]
  validated=pair_count+successor_pairs
  if validated>eligible:
   raise ValueError("SOURCE_SUCCESSOR_COVERAGE_OVERFLOW")
  result["versionedSourceReview"]={
   "eligibleLocalePairs":eligible,"historicalWitnessPairs":pair_count,
   "successorWitnessPairs":successor_pairs,"eligibleLocalePairsVerified":validated,
   "eligibleLocalePairsRemaining":eligible-validated,
   "fourLocaleReadyOnSameWitness":ready,"splitWitnessIds":split_witness_ids,
   "publicationAuthorized":False,"runtimePublished":False,"humanCertified":False,
  }
 return result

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
