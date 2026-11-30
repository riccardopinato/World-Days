#!/usr/bin/env python3
"""Recover the 36 independently researched, untranslated World Days originals.

The pilot originals already have claimed institutional evidence; they are NOT
Qwen/Wikipedia drafts. The pipeline translates each original once, flags
unsupported source assertions, persists per-locale results and prepares source
dossiers for review. It cannot certify or publish stories by itself.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from fasttrack_qwen_editorial_v2 import (
    LOCALES, TARGETS, LANG_MARKERS, dump, load, quality, sha, tokens,
)

ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "data/editorial/reviews/fasttrack_bulk_originals_pilot_20261129.json"
INDEX = ROOT / "data/market/wave12_diplomatic_158_countries_20261111.json"
LEDGER = ROOT / "data/editorial/reviews/fasttrack_qwen_primary_originals_recovery.json"
EXPORT_DIR = ROOT / "data/editorial/reviews/qwen_primary_originals_export"
READY = "QA_SIX_LOCALE_READY_PENDING_DIRECT_SOURCE_REVIEW"
YEAR = re.compile(r"(?<!\d)[1-9]\d{2,3}(?!\d)")
DATE = re.compile(r"^(0[1-9]|1[0-2])-([0-2]\d|3[01])$")
BANNED_HOSTS = frozenset(("wikipedia.org", "en.wikipedia.org", "example.com", "localhost"))
EVIDENCE_STATUS = "PRIMARY_INSTITUTIONAL_WEB_REVIEW"
NATIVE = {
    "en": "English", "it": "Italian", "es": "Spanish",
    "fr": "French", "de": "German", "pt": "Portuguese",
    "ar": "Arabic", "sr": "Serbian",
}
QA_PASS = "QA_STRUCTURAL_PASS_NOT_HISTORICALLY_VERIFIED"
DIGIT_TRANSLATION = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


def historical_years(value):
    return set(YEAR.findall(str(value).translate(DIGIT_TRANSLATION)))



def canonical_index(doc):
    records = doc["records"]
    index = {x["id"]: x for x in records}
    if len(index) != len(records):
        raise ValueError("duplicate canonical observance ID")
    return index


def fixed_date(entry):
    rules = entry.get("recurrenceRules", [])
    fixed = [f'{int(r["month"]):02d}-{int(r["day"]):02d}' for r in rules
             if r.get("kind") == "FIXED_DATE"]
    return set(fixed)


def source_fingerprint(row, canonical):
    return sha({
        "id": row["id"], "originalLocale": row.get("originalLocale"),
        "original": row.get("original"), "date": row.get("date"),
        "evidence": row.get("sourceEvidence"),
        "canonical": canonical.get("canonicalTitleEn"),
        "rules": canonical.get("recurrenceRules"),
    })


def inspect_source(row, canonical, pending):
    oid = row.get("id")
    if oid not in canonical:
        return "HOLD_UNKNOWN_CANONICAL_ID", []
    if oid not in pending:
        return "SUPERSEDED_BY_APP_CATALOG_OR_NOT_PENDING", []
    if row.get("originalKind") != "ORIGINAL_EDITORIAL_SYNTHESIS":
        return "HOLD_NOT_ORIGINAL_RESEARCH", []
    if row.get("runtimePublished") is not False:
        return "HOLD_PREMATURE_PUBLISH_FLAG", []
    prose = row.get("original")
    if (row.get("originalLocale") not in NATIVE or not isinstance(prose, str)
            or len(prose.strip()) < 220):
        return "HOLD_SOURCE_ORIGINAL_MISSING", []
    if row.get("translations") not in ({}, None):
        return "HOLD_PILOT_HAS_PREEXISTING_TRANSLATIONS", []
    if (not isinstance(row.get("date"), str) or not DATE.fullmatch(row["date"])
            or row["date"] not in fixed_date(canonical[oid])):
        return "HOLD_CANONICAL_DATE_CONFLICT", []
    evidence = row.get("sourceEvidence")
    if not isinstance(evidence, list) or not evidence:
        return "HOLD_MISSING_PRIMARY_EVIDENCE", []
    url_seen = set()
    for source in evidence:
        if not isinstance(source, dict):
            return "HOLD_INVALID_SOURCE_ENTRY", []
        raw = source.get("url", "")
        p = urlsplit(raw)
        if (p.scheme != "https" or not p.hostname or p.hostname in BANNED_HOSTS
                or p.path in ("", "/") or raw in url_seen):
            return "HOLD_INVALID_INSTITUTIONAL_SOURCE", []
        url_seen.add(raw)
        if (source.get("verificationStatus") != EVIDENCE_STATUS
                or source.get("sourceRelation") != "DIRECT_NATIVE_LANGUAGE_DOCUMENT"
                or source.get("documentLocale") != row.get("originalLocale")
                or len(str(source.get("claim", ""))) < 55):
            return "HOLD_UNSCOPED_EVIDENCE_CLAIM", []
    if len(historical_years(prose)) < 1:
        return "HOLD_MISSING_HISTORICAL_YEAR", []
    return "ELIGIBLE_SOURCE_ORIGINAL_FOR_TRANSLATION_PENDING_CLAIM_REVIEW", evidence


def prepare(pilot, canonical_doc, queue, previous, limit):
    originals = pilot["records"]
    if len(originals) != 36 or len({x["id"] for x in originals}) != 36:
        raise ValueError("source pilot must contain exactly 36 distinct originals")
    if not isinstance(limit, int) or not 1 <= limit <= 100:
        raise ValueError("batch size must be 1..100")
    canonical = canonical_index(canonical_doc)
    if queue.get("pendingCount") != len(queue.get("records", [])):
        raise ValueError("invalid authoritative pending queue")
    pending = {x["id"] for x in queue["records"]}
    old_rows = (previous or {}).get("records", [])
    old = {x["id"]: x for x in old_rows}
    if len(old) != len(old_rows):
        raise ValueError("duplicate persistent QA ID")
    eligible, holds, retired, unchanged = [], [], [], 0
    for row in originals:
        oid = row["id"]
        fingerprint = source_fingerprint(row, canonical.get(oid, {}))
        prior = old.get(oid, {})
        status, evidence = inspect_source(row, canonical, pending)
        same = prior.get("fingerprint") == fingerprint
        if status.startswith("SUPERSEDED"):
            if prior.get("status") == "SUPERSEDED_BY_APP_CATALOG_OR_NOT_PENDING":
                unchanged += 1
                continue
            if len(eligible) + len(holds) + len(retired) >= limit:
                break
            retired.append({"id": oid, "queryTitle": canonical[oid]["canonicalTitleEn"],
                            "fingerprint": fingerprint, "status": status})
            continue
        need_repair = (same and prior.get("status") == "HOLD_TRANSLATION_QA"
                       and int(prior.get("repairRounds", 0)) < 2)
        newly_supported_locale = (same and status.startswith("ELIGIBLE")
                                  and prior.get("status") == "HOLD_SOURCE_ORIGINAL_MISSING")
        if same and not (need_repair or newly_supported_locale):
            unchanged += 1
            continue
        if len(eligible) + len(holds) + len(retired) >= limit:
            break
        title = canonical.get(oid, {}).get("canonicalTitleEn", oid)
        entry = {
            "id": oid, "queryTitle": title, "fingerprint": fingerprint,
            "status": status, "sourceLocale": row.get("originalLocale", "unknown"),
            "draft": row["original"] if status.startswith("ELIGIBLE") else "",
            "matchedSecondaryLeads": [],
            "recordOrigin": "INSTITUTIONAL_RESEARCH_PILOT_36",
            "primarySourceVerified": False, "runtimePublished": False,
            "humanCertified": False,
        }
        if status.startswith("ELIGIBLE"):
            entry["sourceEvidence"] = evidence
            entry["country"] = canonical[oid]["country"]
            entry["date"] = row["date"]
            entry["cohort"] = row.get("cohort")
            if need_repair:
                errors = {x.split(":", 1)[0] for x in prior.get("localeIssues", [])}
                entry["retryLocales"] = sorted(errors & set(LOCALES)) or list(LOCALES)
                entry["preservedTranslations"] = {
                    l: v for l, v in prior.get("translations", {}).items()
                    if l in LOCALES and l not in entry["retryLocales"] and isinstance(v, str)
                }
            eligible.append(entry)
        else:
            holds.append(entry)
    return {
        "schemaVersion": 1,
        "mode": "SOURCE_ORIGINALS_BULK_RECOVERY_NOT_AUTO_PUBLISH",
        "source": "EXISTING_36_INSTITUTIONAL_SOURCE_PILOT",
        "locales": list(LOCALES), "totalPilotOriginals": len(originals),
        "eligible": eligible, "holds": holds, "retired": retired,
        "batchSize": len(eligible) + len(holds) + len(retired),
        "unchanged": unchanged,
    }


def locale_needs_model(batch, locale):
    if locale not in LOCALES:
        raise ValueError("unsupported translation locale")
    return any(
        locale != row["sourceLocale"]
        and (locale not in row.get("preservedTranslations", {})
             or locale in row.get("retryLocales", []))
        for row in batch["eligible"]
    )


def translation_prompt(original, source_locale, target_locale, failure=None):
    instruction = (
        "You are a historical translator. Translate the COMPLETE source article "
        "from " + NATIVE[source_locale] + " into " + NATIVE[target_locale] +
        ". Output only fluent " + NATIVE[target_locale] + " prose, without a "
        "heading, preface, markdown or explanation. Preserve all proper names, "
        "dates, full historical years, uncertainty, civic meaning and geography; "
        "invent no additional people, institutions, laws, anniversaries or sources. "
        "Use Western digits for years. This text is research pending factual review."
    )
    if failure:
        instruction += " Previous output failed QA for " + failure + "; correct it."
    return [
        {"role": "system", "content": instruction},
        {"role": "user", "content": (
            "Translate the following complete " + NATIVE[source_locale] +
            " historical text into " + NATIVE[target_locale] + ":\n\n" + original)},
    ]


def quality_native(original, translated, target_locale, source_locale):
    if not isinstance(translated, str):
        return "HOLD_NON_TEXT_TRANSLATION"
    value = translated.strip()
    if target_locale == source_locale and target_locale in LOCALES:
        return QA_PASS if value == original.strip() else "HOLD_SOURCE_NATIVE_CHANGED"
    if len(value) < 120 or len(value) > max(3500, len(original) * 2.8):
        return "HOLD_TRANSLATION_LENGTH"
    if value.casefold() == original.strip().casefold():
        return "HOLD_UNTRANSLATED_SOURCE_COPY"
    if value.startswith(chr(96) * 3) or re.search(
            r"\b(as an ai|here is the translation|i cannot|insufficient_evidence)\b", value, re.I):
        return "HOLD_TRANSLATION_META_RESPONSE"
    if historical_years(value) != historical_years(original):
        return "HOLD_TRANSLATION_YEAR_MISMATCH"
    translated_words = set(tokens(value))
    if target_locale == "en":
        english = {"the", "and", "was", "with", "from", "country", "state",
                   "history", "independence", "national", "republic", "became"}
        if not translated_words.intersection(english):
            return "HOLD_ENGLISH_LANGUAGE_PLAUSIBILITY"
    elif target_locale == "pt":
        # Real Portuguese narrative from Uganda was falsely rejected for using
        # natural "em", "comemora" and "independência" rather than tiny stopword set.
        pt_words = {"comemora", "independencia", "governo", "assembleia",
                    "instituicoes", "soberania", "politica", "colonial",
                    "data", "pais", "republica", "historica", "independente"}
        if len(translated_words.intersection(pt_words | LANG_MARKERS["pt"])) < 2:
            return "HOLD_LANGUAGE_PLAUSIBILITY"
    elif not translated_words.intersection(LANG_MARKERS[target_locale]):
        return "HOLD_LANGUAGE_PLAUSIBILITY"
    return QA_PASS


def translate_native(batch, locale, model, output):
    if locale not in LOCALES:
        raise ValueError("unsupported target locale")
    records = []
    for row in batch["eligible"]:
        rec = {"id": row["id"], "fingerprint": row["fingerprint"], "locale": locale,
               "status": "HOLD_TRANSLATION_MODEL_ERROR", "text": "", "attempts": 0}
        source_locale = row["sourceLocale"]
        original = row["draft"]
        preserved = row.get("preservedTranslations", {})
        if locale == source_locale:
            rec["text"] = original
            rec["status"] = QA_PASS
        elif locale in preserved and locale not in row.get("retryLocales", []):
            rec["text"] = preserved[locale]
            rec["status"] = quality_native(original, rec["text"], locale, source_locale)
        else:
            issue = None
            for attempt in range(1, 4):
                rec["attempts"] = attempt
                try:
                    response = model.create_chat_completion(
                        messages=translation_prompt(original, source_locale, locale, issue),
                        max_tokens=740, temperature=0.15 if attempt == 1 else 0.3,
                        top_p=0.85)
                    text = response["choices"][0]["message"]["content"].strip()
                    rec["text"] = text
                    rec["status"] = quality_native(original, text, locale, source_locale)
                    if rec["status"] == QA_PASS:
                        break
                    issue = rec["status"]
                except Exception as exc:
                    rec["errorType"] = type(exc).__name__
                    issue = type(exc).__name__
        records.append(rec)
        dump(output, {"schemaVersion": 1, "locale": locale, "records": records})
        print("SOURCE_NATIVE_LOCALE", locale, row["id"], "from", source_locale,
              rec["status"], "attempts", rec["attempts"], flush=True)
    if not records:
        dump(output, {"schemaVersion": 1, "locale": locale, "records": []})
    return records


def finish(batch, packets, previous):
    rows_before = (previous or {}).get("records", [])
    index = {x["id"]: x for x in rows_before}
    if len(index) != len(rows_before):
        raise ValueError("duplicate IDs in source-original recovery ledger")
    by_locale = {}
    for locale in LOCALES:
        packet = packets.get(locale, {"locale": locale, "records": []})
        if packet.get("locale") != locale:
            raise ValueError("wrong translated locale packet")
        rows = packet.get("records", [])
        items = {x["id"]: x for x in rows}
        if len(items) != len(rows):
            raise ValueError("duplicated translation ID in locale packet")
        by_locale[locale] = items
    for row in batch.get("retired", []):
        old = dict(index.get(row["id"], {}))
        old.update({"id": row["id"], "fingerprint": row["fingerprint"],
                    "queryTitle": row["queryTitle"],
                    "status": "SUPERSEDED_BY_APP_CATALOG_OR_NOT_PENDING",
                    "publicationAuthorized": False, "runtimePublished": False,
                    "primarySourceVerified": False, "humanCertified": False})
        index[row["id"]] = old
    for row in batch["holds"]:
        index[row["id"]] = {
            "id": row["id"], "fingerprint": row["fingerprint"],
            "queryTitle": row["queryTitle"], "status": row["status"],
            "recordOrigin": row["recordOrigin"], "sourceLocale": row["sourceLocale"],
            "translations": {}, "sourceEvidence": [],
            "primarySourceVerified": False, "humanCertified": False,
            "runtimePublished": False,
        }
    for row in batch["eligible"]:
        oid = row["id"]
        translated, errors = {}, []
        native_locale = row["sourceLocale"]
        for locale in LOCALES:
            item = by_locale[locale].get(oid)
            if locale == native_locale:
                translated[locale] = row["draft"]
                if item and (item.get("fingerprint") != row["fingerprint"]
                             or item.get("text", "").strip() != row["draft"].strip()):
                    errors.append(locale + ":ORIGINAL_TEXT_MISMATCH")
                continue
            if (item is None and locale == "en" and native_locale == "en"):
                # Backward compatibility: first 22-source run was a five-lane
                # en-origin run with no separate English packet.
                translated[locale] = row["draft"]
                continue
            if item is None or item.get("fingerprint") != row["fingerprint"]:
                errors.append(locale + ":MISSING_OR_STALE")
                continue
            if item.get("status") != QA_PASS:
                errors.append(locale + ":" + str(item.get("status", "UNKNOWN")))
            if item.get("text"):
                translated[locale] = item["text"]
        previous_row = index.get(oid, {})
        rounds = (int(previous_row.get("repairRounds", 0))
                  if previous_row.get("fingerprint") == row["fingerprint"] else 0)
        if errors:
            rounds += 1
        index[oid] = {
            "id": oid, "queryTitle": row["queryTitle"],
            "fingerprint": row["fingerprint"], "status": READY
            if not errors and len(translated) == len(LOCALES) else "HOLD_TRANSLATION_QA",
            "recordOrigin": row["recordOrigin"], "sourceLocale": native_locale,
            "sourceOriginal": row["draft"],
            "country": row["country"], "date": row["date"],
            "sourceEvidence": row["sourceEvidence"],
            "translations": translated, "localeIssues": errors,
            "repairRounds": rounds, "primarySourceVerified": False,
            "humanCertified": False, "runtimePublished": False,
        }
    result = [index[k] for k in sorted(index)]
    summary = {}
    for row in result:
        st = row["status"]
        summary[st] = summary.get(st, 0) + 1
        if row.get("runtimePublished") or row.get("primarySourceVerified") or row.get("humanCertified"):
            raise ValueError("review-only invariant broken")
    return {"schemaVersion": 1, "mode": "PRIMARY_ORIGINALS_NATIVE_MULTILINGUAL_QWEN",
            "locales": list(LOCALES), "records": result,
            "statusCounts": summary, "publicationAuthorized": False}


def export(ledger, canonical_doc, cohorts):
    canonical = canonical_index(canonical_doc)
    result = {"schemaVersion": 1, "mode": "PREPARED_SOURCE_ORIGINALS_FOR_DIRECT_CLAIM_REVIEW",
              "records": [], "holds": [], "humanSignoff": False,
              "runtimePublishedByExporter": False}
    for row in ledger["records"]:
        if row.get("recordOrigin") != "INSTITUTIONAL_RESEARCH_PILOT_36":
            continue
        oid = row["id"]
        if row.get("status") != READY:
            result["holds"].append({"id": oid, "reason": row.get("status", "UNKNOWN")})
            continue
        translations = row.get("translations", {})
        years = {l: historical_years(translations.get(l, "")) for l in LOCALES}
        issues = []
        if set(translations) != set(LOCALES):
            issues.append("LOCALES_INCOMPLETE")
        if any(len(translations.get(l, "").strip()) < 165 for l in LOCALES):
            issues.append("SHORT_TRANSLATION")
        if len({tuple(sorted(x)) for x in years.values()}) != 1:
            issues.append("HISTORICAL_YEAR_DRIFT")
        if oid not in cohorts:
            issues.append("NO_CANONICAL_COHORT")
        if row.get("date") not in fixed_date(canonical[oid]):
            issues.append("CANONICAL_DATE_DRIFT")
        evidence = row.get("sourceEvidence", [])
        if not evidence:
            issues.append("MISSING_SOURCE_EVIDENCE")
        # A summary claim is not the entire webpage. If years asserted in the
        # original are not mentioned in ANY source claim, require direct review.
        source_years = {y for e in evidence for y in historical_years(e.get("claim", ""))}
        uncovered_years = sorted(years["en"] - source_years)
        if uncovered_years:
            issues.append("HISTORICAL_YEARS_NOT_SUPPORTED_BY_SOURCE_CLAIM")
        if issues:
            result["holds"].append({"id": oid, "reason": ",".join(issues),
                                    "uncoveredYears": uncovered_years})
            continue
        doc = {
            "schemaVersion": 1, "cohort": cohorts[oid], "id": oid,
            "status": "AI_DRAFT_SIX_LOCALE_SOURCE_CHECKED_NOT_RUNTIME_PUBLISHED",
            "review": "PENDING", "date": row["date"], "country": canonical[oid]["country"],
            "documentedIntroductionYear": None,
            "yearMeaning": "Historical years in the original describe the event, not proven holiday enactment dates.",
            "authority": "; ".join(sorted({urlsplit(s["url"]).hostname for s in evidence})),
            "dateReason": "Canonical date from the World Days governmental diplomatic index; source claims require direct page review.",
            "sourceEvidence": evidence,
            "narratives": {l: translations[l].strip() for l in LOCALES},
            "runtimeRichEditorialApproved": False,
            "scopeDecision": {"state": "HOLD", "reason": "DIRECT_CLAIM_AND_TRANSLATION_REVIEW_REQUIRED"},
            "qwenRecovery": {
                "originalFingerprint": row["fingerprint"],
                "sourceType": "PREEXISTING_INSTITUTIONAL_SYNTHESIS",
                "machineTranslationQA": True,
                "humanCertified": False, "autoApproved": False,
            },
        }
        path = EXPORT_DIR / ("fasttrack_bulk_" + oid + ".json")
        dump(path, doc)
        raw = path.read_bytes()
        blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        result["records"].append({"id": oid, "sourceFile": str(path.relative_to(ROOT)),
                                   "sourceBlobSha": blob, "status": "PENDING_DIRECT_SOURCE_REVIEW"})
    return result


def cohorts_from_queues():
    result = {}
    folder = ROOT / "reports/editorial_curated_428_origin_research"
    for n in range(1, 6):
        path = folder / f"cohort_{n:02d}_ordered_ids.json"
        if not path.exists():
            raise ValueError("run dataset build to generate canonical 428 cohort queues")
        for oid in load(path)["ids"]:
            if oid in result:
                raise ValueError("overlapping canonical cohort ID")
            result[oid] = n
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--originals", type=Path, default=PILOT)
    p.add_argument("--canonical", type=Path, default=INDEX)
    p.add_argument("--queue", type=Path, required=True)
    p.add_argument("--previous", type=Path, default=LEDGER)
    p.add_argument("--limit", type=int, default=36)
    p.add_argument("--out", type=Path, required=True)
    t = sub.add_parser("translate-native")
    t.add_argument("--gate", type=Path, required=True)
    t.add_argument("--locale", choices=LOCALES, required=True)
    t.add_argument("--model", type=Path, required=True)
    t.add_argument("--out", type=Path, required=True)
    f = sub.add_parser("finish")
    f.add_argument("--gate", type=Path, required=True)
    f.add_argument("--translation-dir", type=Path, required=True)
    f.add_argument("--previous", type=Path, default=LEDGER)
    f.add_argument("--out", type=Path, default=LEDGER)
    x = sub.add_parser("export")
    x.add_argument("--ledger", type=Path, default=LEDGER)
    x.add_argument("--canonical", type=Path, default=INDEX)
    x.add_argument("--out", type=Path, default=ROOT /
                   "data/editorial/reviews/fasttrack_qwen_primary_recovery_candidates.json")
    args = parser.parse_args()
    if args.command == "prepare":
        previous = load(args.previous) if args.previous.exists() else None
        batch = prepare(load(args.originals), load(args.canonical),
                        load(args.queue), previous, args.limit)
        dump(args.out, batch)
        print("SOURCE_ORIGINALS_PREPARED", json.dumps({
            "totalOriginals": batch["totalPilotOriginals"],
            "eligibleForTranslation": len(batch["eligible"]),
            "hold": len(batch["holds"]), "retired": len(batch["retired"]),
            "unchanged": batch["unchanged"]}, sort_keys=True))
    elif args.command == "translate-native":
        batch = load(args.gate)
        model = None
        if locale_needs_model(batch, args.locale):
            from llama_cpp import Llama
            import os
            model = Llama(model_path=str(args.model), n_ctx=4096,
                          n_threads=min(4, max(1, os.cpu_count() or 2)),
                          n_gpu_layers=0, verbose=False)
        translate_native(batch, args.locale, model, args.out)
    elif args.command == "finish":
        packets = {
            locale: load(args.translation_dir / ("translation_" + locale + ".json"))
            for locale in LOCALES
            if (args.translation_dir / ("translation_" + locale + ".json")).exists()
        }
        previous = load(args.previous) if args.previous.exists() else None
        ledger = finish(load(args.gate), packets, previous)
        dump(args.out, ledger)
        print("SOURCE_ORIGINALS_QA", json.dumps(ledger["statusCounts"], sort_keys=True))
    else:
        ledger = load(args.ledger)
        pending = export(ledger, load(args.canonical), cohorts_from_queues())
        dump(args.out, pending)
        print("SOURCE_ORIGINALS_EXPORT", len(pending["records"]),
              "ready for direct evidence review;", len(pending["holds"]), "HOLD")


if __name__ == "__main__":
    main()
