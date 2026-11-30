#!/usr/bin/env python3
"""Offline Qwen editorial stage: relevance gate, five locales, hold-only QA ledger.

No AI API, no automatic publication, no unsupported source certification.
"""
import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path

LOCALES = ("en", "it", "es", "fr", "de", "pt")
TARGETS = LOCALES[1:]
YEAR = re.compile(r"\b[1-9]\d{2,3}\b")
STOP = frozenset(("day", "national", "world", "international", "observance",
                  "commemoration", "holiday", "observed", "w13", "eures",
                  "dfat", "remembrance", "celebration", "the", "of", "and",
                  "in", "for", "on", "a", "an", "s"))
LANG_MARKERS = {
    "it": frozenset(("della", "degli", "delle", "sono", "viene", "questo", "stata", "dopo", "durante")),
    "es": frozenset(("del", "las", "los", "fue", "esta", "este", "durante", "despues", "tambien")),
    "fr": frozenset(("les", "des", "dans", "cette", "est", "sont", "pour", "avec", "ete")),
    "de": frozenset(("die", "der", "das", "und", "ist", "wurde", "eine", "den", "mit")),
    "pt": frozenset(("dos", "das", "pela", "pelo", "foi", "sao", "durante", "esta", "uma")),
}
DRAFT_STATUS = "DRAFT_REQUIRES_INSTITUTIONAL_FACT_CHECK_AND_NATIVE_LANGUAGE"
READY = "QA_TRANSLATIONS_COMPLETE_HOLD_PRIMARY_SOURCES"
MODEL_ERROR = "HOLD_TRANSLATION_MODEL_ERROR"


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def dump(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


def sha(obj):
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def tokens(text):
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()
    return re.findall(r"[a-z]{3,}", ascii_text)


def matching_leads(title, leads):
    key = [t for t in tokens(title) if t not in STOP]
    if not key:
        return []
    found = []
    for lead in leads:
        if not isinstance(lead, dict) or lead.get("sourceType") != "SECONDARY_DISCOVERY_NOT_INSTITUTIONAL":
            continue
        if not str(lead.get("url", "")).startswith("https://") or len(str(lead.get("excerpt", ""))) < 80:
            continue
        title_words = tokens(str(lead.get("title", "")))
        matched = sum(any(k == t or (len(k) >= 5 and len(t) >= 5 and k[:5] == t[:5])
                          for t in title_words) for k in key)
        # Match at least two distinctive terms in one source TITLE, not
        # unrelated references to a person in a ship or street article.
        if len(key) == 1:
            # One distinctive token is common for country national days.
            # Accept only when the page TITLE also names the observance,
            # never a generic country article or a different national topic.
            canonical = tokens(title)
            if "national" in canonical:
                observance_match = "day" in title_words and any(
                    term in title_words for term in ("national", "independence", "republic"))
            elif "world" in canonical:
                observance_match = "world" in title_words and "day" in title_words
            elif "international" in canonical:
                observance_match = "international" in title_words and "day" in title_words
            else:
                observance_match = False
            if matched == 1 and observance_match:
                found.append(lead)
        elif matched >= max(2, (2 * len(key) + 2) // 3):
            found.append(lead)
    return found


def fingerprint(row):
    return sha({k: row.get(k) for k in ("id", "queryTitle", "titleProvisional",
                                       "status", "draft", "draftLocale", "researchLeads")})


def inspect(row):
    if row.get("status") != DRAFT_STATUS:
        return "HOLD_DISCOVERY_NOT_DRAFT", []
    if row.get("titleProvisional"):
        return "HOLD_PROVISIONAL_TITLE", []
    title, prose = row.get("queryTitle", ""), row.get("draft", "")
    if not isinstance(title, str) or not isinstance(prose, str) or len(prose.strip()) < 220:
        return "HOLD_SHORT_OR_EMPTY_DRAFT", []
    if row.get("draftLocale") != "en":
        return "HOLD_SOURCE_LOCALE", []
    relevant = matching_leads(title, row.get("researchLeads", []))
    if not relevant:
        return "HOLD_UNRELATED_SECONDARY_SOURCES", []
    source_years = set(YEAR.findall(" ".join(str(x.get("excerpt", "")) for x in relevant)))
    if set(YEAR.findall(prose)) - source_years:
        return "HOLD_UNSUPPORTED_HISTORICAL_YEARS", relevant
    if re.search(r"\b(as an ai|language model|unable to comply|insufficient_evidence)\b", prose, re.I):
        return "HOLD_META_RESPONSE", relevant
    return "ELIGIBLE_FOR_TRANSLATION_SECONDARY_ONLY", relevant


def gate(candidates, previous, limit):
    rows = candidates.get("records", [])
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)) or not isinstance(limit, int) or limit < 1:
        raise ValueError("invalid candidate IDs or limit")
    old = {r["id"]: r for r in (previous or {}).get("records", [])}
    selected, holds, retired = [], [], []
    # Keep duplicate evidence across separate scheduled batches, not only
    # within the current in-memory selection.
    seen = {}
    for previous_row in (previous or {}).get("records", []):
        earlier = previous_row.get("translations", {}).get("en")
        if isinstance(earlier, str) and earlier.strip():
            seen.setdefault(sha(re.sub(r"\s+", " ", earlier.strip())), previous_row["id"])
    for r in rows:
        # Keep the draft and translations in their separate audit repositories;
        # tell the ledger that an independent primary-backed article has
        # superseded this candidate, without treating AI prose as published.
        if r.get("retiredFromQueue") is True:
            previous_row = next((x for x in (previous or {}).get("records", [])
                                 if x["id"] == r["id"]), {})
            if previous_row.get("status") != "SUPERSEDED_BY_INSTITUTIONAL_APP_IMPORT":
                if len(selected) + len(holds) + len(retired) >= limit:
                    break
                retired.append({"id": r["id"], "fingerprint": fingerprint(r),
                                "queryTitle": r.get("queryTitle", "")})
            continue
        digest = fingerprint(r)
        prior = old.get(r["id"], {})
        same_source = prior.get("fingerprint") == digest
        repair = (same_source and prior.get("status") == "HOLD_TRANSLATION_QA"
                  and int(prior.get("repairRounds", 0)) < 2)
        if same_source and not repair:
            continue
        if len(selected) + len(holds) + len(retired) >= limit:
            break
        status, relevant = inspect(r)
        prose_digest = sha(re.sub(r"\s+", " ", str(r.get("draft", "")).strip()))
        if status.startswith("ELIGIBLE") and prose_digest in seen and seen[prose_digest] != r["id"]:
            status = "HOLD_DUPLICATE_PROSE"
        if status.startswith("ELIGIBLE"):
            seen[prose_digest] = r["id"]
        entry = {
            "id": r["id"], "fingerprint": digest, "queryTitle": r.get("queryTitle", ""),
            "status": status, "draft": r.get("draft", "") if status.startswith("ELIGIBLE") else "",
            "sourceLocale": "en", "matchedSecondaryLeads": [
                {"title": x["title"], "url": x["url"], "excerptSha256": sha(x.get("excerpt", ""))}
                for x in relevant],
            "primarySourceVerified": False, "runtimePublished": False,
            "humanCertified": False,
        }
        if repair and status.startswith("ELIGIBLE"):
            failed = {x.split(":", 1)[0] for x in prior.get("localeIssues", [])}
            retry_locales = sorted(x for x in failed if x in TARGETS)
            entry["retryLocales"] = retry_locales if retry_locales else list(TARGETS)
            entry["preservedTranslations"] = {
                k: v for k, v in prior.get("translations", {}).items()
                if k in TARGETS and k not in entry["retryLocales"] and isinstance(v, str)
            }
        (selected if status.startswith("ELIGIBLE") else holds).append(entry)
    return {"schemaVersion": 1, "mode": "QWEN_3B_SECOND_STAGE_REVIEW_ONLY",
            "source": "PERSISTENT_QWEN_CANDIDATE_BRANCH", "locales": list(LOCALES),
            "eligible": selected, "holds": holds, "retired": retired,
            "batchSize": len(selected) + len(holds) + len(retired)}


def prompt(english, locale, retry_issue=None):
    lang = {"it": "Italian", "es": "Spanish", "fr": "French",
            "de": "German", "pt": "Portuguese"}[locale]
    extra = (" The previous answer was rejected for " + retry_issue +
             ". Translate the complete article properly and never repeat English prose."
             if retry_issue else "")
    return [
        {"role": "system", "content": (
            "You are a professional " + lang + " translator. Write EXCLUSIVELY in " +
            lang + ". Do not reproduce the original English text. Preserve every "
            "proper name, date, year and uncertain claim; invent no facts, institutions, "
            "sources or legislative status. Return only the full translated article."
            + extra)},
        {"role": "user", "content": (
            "Translate this ENTIRE English historical working draft into natural " +
            lang + ". Preserve all years exactly and do not add an introduction:\n\n" +
            english)},
    ]


def quality(english, translated, locale):
    if not isinstance(translated, str):
        return "HOLD_NON_TEXT_TRANSLATION"
    result = translated.strip()
    if len(result) < 120 or len(result) > max(3500, len(english) * 2.8):
        return "HOLD_TRANSLATION_LENGTH"
    if result.lower() == english.strip().lower():
        return "HOLD_UNTRANSLATED_ENGLISH_COPY"
    if result.startswith(chr(96) * 3) or re.search(
            r"\b(as an ai|here is the translation|i cannot|insufficient_evidence)\b", result, re.I):
        return "HOLD_TRANSLATION_META_RESPONSE"
    if set(YEAR.findall(english)) != set(YEAR.findall(result)):
        return "HOLD_TRANSLATION_YEAR_MISMATCH"
    if not set(tokens(result)).intersection(LANG_MARKERS[locale]):
        return "HOLD_LANGUAGE_PLAUSIBILITY"
    return "QA_STRUCTURAL_PASS_NOT_HISTORICALLY_VERIFIED"


def locale_needs_model(batch, locale):
    return any(locale not in row.get("preservedTranslations", {})
               or locale in row.get("retryLocales", []) for row in batch["eligible"])


def translate(batch, locale, model, out):
    if locale not in TARGETS:
        raise ValueError("unsupported locale")
    records = []
    for row in batch["eligible"]:
        rec = {"id": row["id"], "fingerprint": row["fingerprint"], "locale": locale,
               "status": MODEL_ERROR, "text": "", "attempts": 0}
        preserved = row.get("preservedTranslations", {})
        if locale in preserved and locale not in row.get("retryLocales", []):
            rec["text"] = preserved[locale]
            rec["status"] = quality(row["draft"], rec["text"], locale)
        else:
            issue = None
            for attempt in range(1, 4):
                rec["attempts"] = attempt
                try:
                    response = model.create_chat_completion(
                        messages=prompt(row["draft"], locale, issue),
                        max_tokens=740, temperature=0.15 if attempt == 1 else 0.30,
                        top_p=0.85)
                    text = response["choices"][0]["message"]["content"].strip()
                    rec["text"] = text
                    rec["status"] = quality(row["draft"], text, locale)
                    if rec["status"] == "QA_STRUCTURAL_PASS_NOT_HISTORICALLY_VERIFIED":
                        break
                    issue = rec["status"]
                except Exception as exc:
                    rec["errorType"] = type(exc).__name__
                    issue = type(exc).__name__
        records.append(rec)
        dump(out, {"schemaVersion": 1, "locale": locale, "records": records})
        print("QWEN_LOCALE", locale, row["id"], rec["status"],
              "attempts", rec["attempts"], flush=True)
    if not records:
        dump(out, {"schemaVersion": 1, "locale": locale, "records": []})
    return records


def finalize(batch, packets, previous):
    rows_before = (previous or {}).get("records", [])
    index = {x["id"]: x for x in rows_before}
    if len(index) != len(rows_before):
        raise ValueError("duplicate IDs in prior review ledger")
    by_locale = {}
    for locale in TARGETS:
        packet = packets[locale]
        if packet.get("locale") != locale:
            raise ValueError("wrong locale artifact")
        rows = packet.get("records", [])
        items = {x["id"]: x for x in rows}
        if len(items) != len(rows):
            raise ValueError("duplicate translation IDs")
        by_locale[locale] = items
    for row in batch.get("retired", []):
        original = dict(index.get(row["id"], {}))
        original.update({"id": row["id"], "fingerprint": row["fingerprint"],
                         "queryTitle": row["queryTitle"],
                         "status": "SUPERSEDED_BY_INSTITUTIONAL_APP_IMPORT",
                         "supersededByPrimarySourceArticle": True,
                         "primarySourceVerified": False, "runtimePublished": False,
                         "humanCertified": False})
        index[row["id"]] = original
    for row in batch["holds"]:
        index[row["id"]] = {
            "id": row["id"], "fingerprint": row["fingerprint"], "queryTitle": row["queryTitle"],
            "status": row["status"], "translations": {}, "primarySourceVerified": False,
            "runtimePublished": False, "humanCertified": False,
            "matchedSecondaryLeads": row["matchedSecondaryLeads"],
        }
    for row in batch["eligible"]:
        translated = {"en": row["draft"]}
        errors = []
        for locale in TARGETS:
            item = by_locale[locale].get(row["id"])
            if item is None or item.get("fingerprint") != row["fingerprint"]:
                errors.append(locale + ":MISSING_OR_STALE")
                continue
            if item.get("status") != "QA_STRUCTURAL_PASS_NOT_HISTORICALLY_VERIFIED":
                errors.append(locale + ":" + item.get("status", "UNKNOWN"))
            if item.get("text"):
                translated[locale] = item["text"]
        previous_row = index.get(row["id"], {})
        repair_rounds = (int(previous_row.get("repairRounds", 0))
                         if previous_row.get("fingerprint") == row["fingerprint"] else 0)
        if errors:
            repair_rounds += 1
        index[row["id"]] = {
            "id": row["id"], "fingerprint": row["fingerprint"], "queryTitle": row["queryTitle"],
            "status": READY if not errors and len(translated) == 6 else "HOLD_TRANSLATION_QA",
            "repairRounds": repair_rounds,
            "translations": translated, "localeIssues": errors,
            "primarySourceVerified": False, "runtimePublished": False,
            "humanCertified": False, "matchedSecondaryLeads": row["matchedSecondaryLeads"],
        }
    result = [index[k] for k in sorted(index)]
    summary = {}
    for row in result:
        summary[row["status"]] = summary.get(row["status"], 0) + 1
        if row.get("runtimePublished") or row.get("humanCertified") or row.get("primarySourceVerified"):
            raise ValueError("review-only invariant broken")
    return {"schemaVersion": 1, "mode": "QWEN_3B_EDITORIAL_SIX_LOCALE_REVIEW_ONLY",
            "locales": list(LOCALES), "records": result, "statusCounts": summary,
            "publicationAuthorized": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    g = sub.add_parser("gate")
    g.add_argument("--candidates", type=Path, required=True)
    g.add_argument("--previous", type=Path)
    g.add_argument("--limit", type=int, default=12)
    g.add_argument("--out", type=Path, required=True)
    t = sub.add_parser("translate")
    t.add_argument("--gate", type=Path, required=True)
    t.add_argument("--locale", choices=TARGETS, required=True)
    t.add_argument("--model", type=Path, required=True)
    t.add_argument("--out", type=Path, required=True)
    f = sub.add_parser("finalize")
    f.add_argument("--gate", type=Path, required=True)
    f.add_argument("--translation-dir", type=Path, required=True)
    f.add_argument("--previous", type=Path)
    f.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "gate":
        previous = load(args.previous) if args.previous and args.previous.exists() else None
        report = gate(load(args.candidates), previous, args.limit)
        dump(args.out, report)
        print("QWEN_GATE", len(report["eligible"]), "eligible", len(report["holds"]), "hold")
    elif args.command == "translate":
        batch = load(args.gate)
        if not batch["eligible"]:
            dump(args.out, {"schemaVersion": 1, "locale": args.locale, "records": []})
            print("QWEN_TRANSLATE_NO_ELIGIBLE", args.locale)
            return
        model = None
        if locale_needs_model(batch, args.locale):
            from llama_cpp import Llama
            import os
            model = Llama(model_path=str(args.model), n_ctx=4096,
                          n_threads=min(4, max(1, os.cpu_count() or 2)),
                          n_gpu_layers=0, verbose=False)
        translate(batch, args.locale, model, args.out)
    else:
        packs = {locale: load(args.translation_dir / ("translation_" + locale + ".json"))
                 for locale in TARGETS}
        previous = load(args.previous) if args.previous and args.previous.exists() else None
        report = finalize(load(args.gate), packs, previous)
        dump(args.out, report)
        print("QWEN_EDITORIAL_QA", json.dumps(report["statusCounts"], sort_keys=True))
        print("PUBLISHABLE=0 PRIMARY_SOURCE_VERIFICATION_REQUIRED")


if __name__ == "__main__":
    main()
