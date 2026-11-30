#!/usr/bin/env python3
"""World Days mass editorial drafting: discovery drafts, never certified originals.

No paid AI API, no auto-publication. Read EXACT 173 pending records from the
post-import build artifact. Create one durable, append-only per-ID output.
Research leads are explicitly non-institutional. A draft NEVER replaces the
original-language, same-language institutional evidence gate in archive builder.
"""
import argparse
import json
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/editorial/reviews/fasttrack_v2_ai_candidates.json"
INDEX = ROOT / "data/market/wave12_diplomatic_158_countries_20261111.json"
UA = "WorldDaysDraftResearch/1.1 (github.com/riccardopinato/World-Days)"

def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def save(doc):
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(OUT)

def title_index():
    data = read(INDEX)
    return {entry["id"]: entry["canonicalTitleEn"] for entry in data["records"]}

def provisional_title(oid):
    # A lookup query only; NOT a validated editorial title.
    parts = oid.split("-", 1)
    return parts[1].replace("-", " ").title() if len(parts) == 2 else oid

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)

def discover(query):
    params = urllib.parse.urlencode({
        "action": "query", "generator": "search", "gsrsearch": query,
        "gsrlimit": 4, "prop": "extracts|info", "inprop": "url",
        "exintro": "1", "explaintext": "1", "exchars": "2400", "format": "json"
    })
    raw = fetch_json("https://en.wikipedia.org/w/api.php?" + params)
    pages = raw.get("query", {}).get("pages", {})
    return [{"url": x["fullurl"], "title": x["title"], "excerpt": x["extract"][:2400],
             "sourceType": "SECONDARY_DISCOVERY_NOT_INSTITUTIONAL"}
            for x in pages.values() if x.get("extract") and x.get("fullurl")]

def eligible(leads, query):
    tokens = set(re.findall(r"[a-z]{4,}", query.lower())) - {
        "national", "day", "international", "world", "anniversary", "commemoration"}
    return bool(leads) and (not tokens or any(
        len(tokens & set(re.findall(r"[a-z]{4,}", (x["title"] + " " + x["excerpt"][:500]).lower()))) >= 1
        for x in leads))

def draft(model, title, leads):
    evidence = "\n\n".join(
        "LEAD: " + p["title"] + "\n" + p["excerpt"] for p in leads
    )
    sys = ("You are preparing an ORIGINAL editorial working draft about a real "
           "commemorative day. Only supplied excerpts may support historical facts. "
           "Do not invent founders, countries, years or official recognition. "
           "Do not pretend secondary sources are official. If extracts are not "
           "clearly about the observance, return INSUFFICIENT_EVIDENCE. "
           "Write 130-200 fluent English words, not verbatim quotations. "
           "This output is unverified and will be checked later.")
    messages = [{"role": "system", "content": sys},
                {"role": "user", "content": f"OBSERVANCE: {title}\nSOURCES:\n{evidence}"}]
    r = model.create_chat_completion(messages=messages, max_tokens=370,
                                     temperature=0.25, top_p=0.9)
    return r["choices"][0]["message"]["content"].strip()

def process(queue, limit, model, research=discover):
    # Runtime truth may shrink as source-backed stories are published.
    # Never infer progress from a stale hard-coded queue size.
    assert queue["pendingCount"] == len(queue["records"])
    assert 0 <= queue["pendingCount"] <= 428
    ids = [r["id"] for r in queue["records"]]
    assert len(set(ids)) == len(ids)
    doc = read(OUT) if OUT.exists() else {
        "schemaVersion": 2, "mode": "AI_MASS_DISCOVERY_DRAFTS_NOT_ORIGINALS",
        "status": "HOLD_UNTIL_PRIMARY_SOURCES_AND_NATIVE_LANGUAGE_VERIFICATION",
        "records": []}
    prior = {r["id"]: r for r in doc["records"]}
    assert len(prior) == len(doc["records"]), "duplicate IDs in cumulative candidate output"
    # A canonical ID leaves the research queue after app publication.
    # Preserve the prior AI draft as immutable research provenance, but never
    # regenerate it or count it as pending. Do not lose earlier work.
    retired = set(prior) - set(ids)
    changed = False
    for oid in retired:
        if prior[oid].get("retiredFromQueue") is not True:
            prior[oid]["retiredFromQueue"] = True
            prior[oid]["retirementReason"] = "NO_LONGER_PENDING_IN_AUTHORITATIVE_APP_CATALOG"
            changed = True
    for oid in set(prior) & set(ids):
        if prior[oid].pop("retiredFromQueue", None) is not None:
            prior[oid].pop("retirementReason", None)
            changed = True
    if changed:
        save(doc)
        print("Reconciled published IDs:", len(retired), flush=True)
    done = {oid for oid, row in prior.items()
            if row.get("status") != "HOLD_RESEARCH_OR_MODEL_ERROR"}
    index = title_index()
    completed = 0
    for row in queue["records"]:
        if row.get("original") or row["id"] in done:
            continue
        if completed >= limit:
            break
        oid = row["id"]
        title = index.get(oid, provisional_title(oid))
        attempt = int(prior.get(oid, {}).get("attempts", 0)) + 1
        result = {"id": oid, "queryTitle": title, "titleProvisional": oid not in index,
                  "status": "HOLD_UNVERIFIED", "runtimePublished": False,
                  "humanCertified": False, "translations": {}, "attempts": attempt}
        try:
            leads = research(title)
            result["researchLeads"] = leads
            if not eligible(leads, title):
                result["status"] = "HOLD_NO_RELEVANT_SECONDARY_LEADS"
            else:
                text = draft(model, title, leads)
                if text == "INSUFFICIENT_EVIDENCE" or len(text) < 165:
                    result["status"] = "HOLD_INSUFFICIENT_EVIDENCE"
                else:
                    result["draft"] = text
                    result["draftLocale"] = "en"
                    result["status"] = "DRAFT_REQUIRES_INSTITUTIONAL_FACT_CHECK_AND_NATIVE_LANGUAGE"
        except Exception as exc:
            result["status"] = ("HOLD_RESEARCH_OR_MODEL_ERROR_RETRY_EXHAUSTED"
                                if attempt >= 3 else "HOLD_RESEARCH_OR_MODEL_ERROR")
            result["errorType"] = type(exc).__name__
        if oid in prior:
            record_position = next(i for i, record in enumerate(doc["records"]) if record["id"] == oid)
            doc["records"][record_position] = result
        else:
            doc["records"].append(result)
        prior[oid] = result
        save(doc)
        completed += 1
        print(f"Processed {completed}/{limit}: {oid} -> {result['status']}", flush=True)
    return completed

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--queue", type=Path, required=True)
    p.add_argument("--model", type=Path, required=True)
    p.add_argument("--limit", type=int, default=30)
    a = p.parse_args()
    if not 1 <= a.limit <= 173:
        p.error("--limit must be between 1 and 173")
    from llama_cpp import Llama
    cpu = min(4, max(1, os.cpu_count() or 2))
    model = Llama(model_path=str(a.model), n_ctx=4096, n_threads=cpu,
                  n_gpu_layers=0, verbose=False)
    print("Processed items:", process(read(a.queue), a.limit, model), flush=True)
    if OUT.exists():
        rows = read(OUT)["records"]
        print("Cumulative genuine drafts:", sum(r.get("status") ==
              "DRAFT_REQUIRES_INSTITUTIONAL_FACT_CHECK_AND_NATIVE_LANGUAGE"
              for r in rows), "of", len(rows), flush=True)

if __name__ == "__main__":
    main()
