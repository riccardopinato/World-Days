#!/usr/bin/env python3
"""Targeted Qwen corrections of 100 source-locked histories; never publish.

The structural ledger is monotonic. Only an independently checked replacement
may override a structurally passing but semantically defective translation.
Records already passing independent QA are never regenerated.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import signal
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tool.fasttrack_qwen_gold_history import (
    QA, HOLD, TARGETS, SOURCE_SHA, SOURCE_VERSION,
    validate, quality, prompt, save, load,
)
from tool.merge_gold_history_review import checked
from tool.qa_gold_history_review import inspect, semantic_outlier

STOP = False
MODE = "GOLD_HISTORY_SEMANTIC_REPAIR_100_REVIEW_ONLY"


def stop(*_):
    global STOP
    STOP = True


def issue(original, translated, locale):
    structural = quality(original, translated, locale)
    if structural != QA:
        return structural
    return semantic_outlier(original, translated, locale)


def defects(source, review, locale):
    originals = {r["observanceId"]: r for r in validate(source)}
    ledger = checked(review, source)
    if locale not in TARGETS:
        raise ValueError("UNSUPPORTED_LOCALE")
    return [
        (originals[rid], issue(
            originals[rid]["research"]["source"]["en"],
            ledger[rid]["locales"].get(locale, {}).get("translation"),
            locale
        ))
        for rid in sorted(originals)
        if issue(
            originals[rid]["research"]["source"]["en"],
            ledger[rid]["locales"].get(locale, {}).get("translation"),
            locale
        )
    ]


def generate(model, original, locale, old_issue):
    src = original["research"]["source"]["en"]
    prompts = {
        "es": "Use ONLY grammatical Spanish, never Italian.",
        "fr": "Use ONLY grammatical French, never Italian or English.",
        "de": "Use ONLY grammatical German, never Italian or English.",
        "pt": "Use ONLY grammatical Portuguese, never Italian.",
    }
    guidance = (
        "Preserve the exact founding institution named in the ENGLISH source. "
        "In particular, UN General Assembly means the legislative General "
        "Assembly, never Secretary-General or General Commission. "
        "Keep 100% of each field's information and the same number of facts. "
        "Do not replace an institution with an invented acronym. "
        "Keep every year in its respective field exactly unchanged. "
        + prompts[locale]
    )
    failure = old_issue
    for attempt in range(1, 5):
        try:
            messages = prompt(original, locale, error=failure)
            messages[0]["content"] += " " + guidance
            response = model.create_chat_completion(
                messages=messages,
                temperature=0.1,
                top_p=0.85,
                max_tokens=1800,
                response_format={"type": "json_object"},
            )
            text = response["choices"][0]["message"]["content"].strip()
            result = json.loads(text)
            failure = issue(src, result, locale)
            if failure is None:
                return {
                    "observanceId": original["observanceId"],
                    "sourceSha256": original["researchInputSha256"],
                    "locale": locale,
                    "status": QA,
                    "translation": result,
                    "attempts": attempt,
                    "issues": [],
                    "runtimePublished": False,
                    "humanCertified": False,
                }
        except Exception as e:
            failure = "MODEL_ERROR_" + type(e).__name__
    return {
        "observanceId": original["observanceId"],
        "sourceSha256": original["researchInputSha256"],
        "locale": locale,
        "status": HOLD,
        "translation": None,
        "attempts": 4,
        "issues": [failure],
        "runtimePublished": False,
        "humanCertified": False,
    }


def lane(source, review, locale, model_path, out, limit=100):
    if not 1 <= limit <= 100:
        raise ValueError("INVALID_SOURCE_LIMIT")
    targets = defects(source, review, locale)[:limit]
    previous = load(out) if Path(out).exists() else {}
    if previous:
        if (previous.get("mode") != MODE
                or previous.get("sourceMainSha") != SOURCE_SHA
                or previous.get("sourceCatalogVersion") != SOURCE_VERSION
                or previous.get("locale") != locale
                or previous.get("publicationAuthorized") is not False):
            raise ValueError("CHECKPOINT_SOURCE_MISMATCH")
    valid_ids = {row["observanceId"]: row for row, _ in targets}
    done = {}
    for result in previous.get("records", []):
        rid = result["observanceId"]
        if (rid not in valid_ids
                or rid in done
                or result.get("sourceSha256") != valid_ids[rid]["researchInputSha256"]):
            raise ValueError("CHECKPOINT_MUTATED_SOURCE")
        done[rid] = result
    pending = [(row, why) for row, why in targets
               if done.get(row["observanceId"], {}).get("status") != QA]
    if pending:
        from llama_cpp import Llama
        model = Llama(model_path=str(model_path), n_ctx=4096,
                      n_threads=4, n_gpu_layers=0, verbose=False)
    else:
        model = None
    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)
    for row, why in pending:
        if STOP:
            break
        corrected = generate(model, row, locale, why)
        done[row["observanceId"]] = corrected
        save(out, {
            "schemaVersion": 1, "mode": MODE, "locale": locale,
            "sourceMainSha": SOURCE_SHA, "sourceCatalogVersion": SOURCE_VERSION,
            "publicationAuthorized": False, "runtimePublished": False,
            "humanCertified": False, "sourceDefectCount": len(targets),
            "records": [done[k] for k in sorted(done)],
        })
        print("GOLD_SEMANTIC_REPAIR", locale, row["observanceId"],
              corrected["status"], flush=True)
    if not Path(out).exists():
        save(out, {
            "schemaVersion": 1, "mode": MODE, "locale": locale,
            "sourceMainSha": SOURCE_SHA, "sourceCatalogVersion": SOURCE_VERSION,
            "publicationAuthorized": False, "runtimePublished": False,
            "humanCertified": False, "sourceDefectCount": len(targets),
            "records": [],
        })
    return len(targets)


def reconcile(source, review, packets):
    originals = {r["observanceId"]: r for r in validate(source)}
    by_id = checked(review, source)
    prior_count = review["localePairsPassingQa"]
    updated = 0
    recovered = 0
    for locale, packet in packets.items():
        if (locale not in TARGETS or packet.get("schemaVersion") != 1
                or packet.get("mode") != MODE or packet.get("locale") != locale
                or packet.get("sourceMainSha") != SOURCE_SHA
                or packet.get("sourceCatalogVersion") != SOURCE_VERSION
                or packet.get("publicationAuthorized") is not False
                or packet.get("runtimePublished") is not False
                or packet.get("humanCertified") is not False):
            raise ValueError("UNTRUSTED_REPAIR_PACKET")
        seen = set()
        for change in packet.get("records", []):
            rid = change["observanceId"]
            if (rid in seen or rid not in originals
                    or change.get("sourceSha256") != originals[rid]["researchInputSha256"]
                    or change.get("locale") != locale
                    or change.get("runtimePublished") is not False
                    or change.get("humanCertified") is not False):
                raise ValueError("REPAIR_CHANGED_SOURCE_OR_DUPLICATE")
            seen.add(rid)
            if change.get("status") != QA:
                continue
            original_text = originals[rid]["research"]["source"]["en"]
            if issue(original_text, change.get("translation"), locale):
                raise ValueError("REPAIR_CLAIMS_FALSE_SEMANTIC_QA:" + rid + ":" + locale)
            prior = by_id[rid]["locales"].get(locale, {})
            if prior.get("status") == QA and issue(original_text, prior["translation"], locale) is None:
                # The independently passing candidate must be preserved.
                continue
            by_id[rid]["locales"][locale] = {
                "status": QA, "translation": change["translation"], "issues": [],
            }
            updated += 1
            if prior.get("status") != QA:
                recovered += 1
    for row in by_id.values():
        row["pendingLocales"] = [
            locale for locale in TARGETS
            if row["locales"].get(locale, {}).get("status") != QA
        ]
        row["status"] = (
            "REVIEW_READY_HOLD_PUBLICATION" if not row["pendingLocales"] else "HOLD_PARTIAL"
        )
    passing = sum(
        x["status"] == QA for row in by_id.values()
        for x in row["locales"].values()
    )
    if passing < prior_count:
        raise ValueError("REGRESSION_ON_STRUCTURAL_PASS")
    full = sum(not row["pendingLocales"] for row in by_id.values())
    result = {
        "schemaVersion": 1,
        "mode": "GOLD_HISTORICAL_STORY_QWEN_100_REVIEW_ONLY",
        "sourceMainSha": SOURCE_SHA, "sourceCatalogVersion": SOURCE_VERSION,
        "eligibleSourceIds": 100, "fourLocaleReadyIds": full,
        "localePairsPassingQa": passing, "localePairsRemaining": 400 - passing,
        "runtimePublished": False, "publicationAuthorized": False,
        "humanCertified": False,
        "records": [by_id[rid] for rid in sorted(by_id)],
    }
    checked(result, source)
    independent = inspect(source, result)
    independent["semanticPairsRepairedOrRecovered"] = updated
    independent["previousStructuralHoldsResolved"] = recovered
    return result, independent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    t = sub.add_parser("translate")
    for x in ("source", "review", "model", "locale", "out"):
        t.add_argument("--" + x, required=True)
    t.add_argument("--limit", type=int, default=100)
    m = sub.add_parser("reconcile")
    for x in ("source", "review", "packets", "out", "report"):
        m.add_argument("--" + x, required=True)
    args = parser.parse_args()
    source = load(args.source)
    review = load(args.review)
    if args.command == "translate":
        print("SOURCE_BOUND_DEFECTS", args.locale,
              lane(source, review, args.locale, args.model, args.out, args.limit))
    else:
        folder = Path(args.packets)
        packets = {
            loc: load(folder / ("repair_" + loc + ".json"))
            for loc in TARGETS
            if (folder / ("repair_" + loc + ".json")).is_file()
        }
        if not packets:
            raise ValueError("NO_REPAIR_PACKETS")
        result, report = reconcile(source, review, packets)
        save(args.out, result)
        save(args.report, report)
        print("GOLD_SEMANTIC_REPAIR_RECONCILED", json.dumps({
            "structuralPass": result["localePairsPassingQa"],
            "independentPass": report["localePairsPassingIndependentQa"],
            "sourceStoriesIndependentFour": report["fourLocaleReadyForSemanticReview"],
            "publicationAuthorized": False,
        }, sort_keys=True))


if __name__ == "__main__":
    main()
