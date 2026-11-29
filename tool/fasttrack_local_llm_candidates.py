#!/usr/bin/env python3
"""CPU-only, no paid API: generate source-grounded editorial CANDIDATES.

Candidates are NOT certified originals and never enter the runtime automatically.
The authoritative 173-ID queue comes from the successful main CI artifact.
"""
import argparse
import json
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "data/editorial/reviews/fasttrack_bulk_originals_pilot_20261129.json"
OUT = ROOT / "data/editorial/reviews/fasttrack_v2_ai_candidates.json"
USER_AGENT = "WorldDaysEditorialResearch/1.0 (github.com/riccardopinato/World-Days)"
WIKI_API = "https://en.wikipedia.org/w/api.php"


def fetch_json(url):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def research(title):
    """Wikipedia is a DISCOVERY lead, never misrepresented as institutional proof."""
    params = urllib.parse.urlencode({
        "action": "query", "generator": "search", "gsrsearch": title,
        "gsrlimit": 3, "prop": "extracts|info", "inprop": "url",
        "exintro": "1", "explaintext": "1", "exchars": "2600", "format": "json"
    })
    pages = fetch_json(WIKI_API + "?" + params).get("query", {}).get("pages", {})
    return [{"url": p.get("fullurl"), "title": p.get("title"),
             "excerpt": p.get("extract", "")[:2600]}
            for p in pages.values() if p.get("extract") and p.get("fullurl")]


def generate(model, title, leads):
    evidence = "\n".join(f"TITLE: {p['title']}\nEXCERPT: {p['excerpt']}" for p in leads)
    prompt = (
        "You are writing a draft historical explanation for World Days. "
        "Use ONLY the supplied excerpts. No invented dates, legislation, people or citations. "
        "If the excerpts do not establish the observance's origin, output exactly INSUFFICIENT_EVIDENCE. "
        "Write 130-190 words in the language of the excerpts (English here), with a coherent narrative. "
        "Do not imply that Wikipedia is an official source. Do not copy sentences verbatim.\n"
        f"OBSERVANCE: {title}\nEVIDENCE:\n{evidence}\nDRAFT:"
    )
    result = model(prompt, max_tokens=340, temperature=0.15, top_p=0.85,
                   repeat_penalty=1.12, stop=["\nOBSERVANCE:", "\nEVIDENCE:"])
    return result["choices"][0]["text"].strip()


def persist(doc):\n    OUT.parent.mkdir(parents=True, exist_ok=True)\n    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")\n\ndef main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", type=Path, required=True,
                        help="editorial_work_archive.json from a successful main CI run")
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=8)
    args = parser.parse_args()
    queue = json.loads(args.queue.read_text(encoding="utf-8"))
    assert queue["pendingCount"] == 173 and len(queue["records"]) == 173
    canonical = {r["id"] for r in queue["records"] if not r.get("original")}
    existing = {r["id"] for r in json.loads(CORPUS.read_text(encoding="utf-8"))["records"]}
    doc = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {
        "schemaVersion": 1, "mode": "AI_DISCOVERY_CANDIDATES_HOLD_NOT_PUBLISHED", "records": []}
    done = {r["id"] for r in doc["records"]}
    pending = [r for r in queue["records"] if r["id"] in canonical - existing - done]
    if not pending:
        print("No remaining IDs to draft"); return
    from llama_cpp import Llama
    model = Llama(model_path=str(args.model), n_ctx=4096, n_threads=max(1, os.cpu_count() or 2),
                  n_gpu_layers=0, verbose=False)
    for row in pending[:args.limit]:
        oid = row["id"]
        # Never infer a national-day title from an ISO code.
        catalog = fetch_catalog.get(oid)
        if not catalog:
            doc["records"].append({"id": oid, "status": "HOLD_MISSING_CATALOG"}); persist(doc)
            print("HOLD missing catalog:", oid); continue
        title = catalog["canonicalTitleEn"]
        try:
            leads = research(title)
            if not leads:
                doc["records"].append({"id": oid, "status": "HOLD_NO_RESEARCH"}); persist(doc)
                print("HOLD no research:", oid); continue
            draft = generate(model, title, leads)
            if draft == "INSUFFICIENT_EVIDENCE" or len(draft) < 165:
                doc["records"].append({"id": oid, "status": "HOLD_INSUFFICIENT_EVIDENCE", "researchLeads": leads}); persist(doc)
                print("HOLD insufficient:", oid); continue
            # This is explicitly NOT a trusted original: institutional verification
            # and native-language sourcing must happen before corpus promotion.
            doc["records"].append({
                "id": oid, "title": title, "originalLocaleCandidate": "en",
                "draft": draft, "researchLeads": leads,
                "status": "HOLD_INSTITUTIONAL_SOURCE_AND_FACT_CHECK",
                "runtimePublished": False, "humanCertified": False,
                "translations": {}
            })
            OUT.parent.mkdir(parents=True, exist_ok=True)
            OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print("Drafted HOLD:", oid)
        except Exception as exc:
            doc["records"].append({"id": oid, "status": "HOLD_GENERATION_ERROR", "errorType": type(exc).__name__}); persist(doc)
            print("HOLD generation error:", oid, type(exc).__name__, str(exc)[:160])


def catalog_index():
    data = json.loads((ROOT / "data/market/wave12_diplomatic_158_countries_20261111.json")
                      .read_text(encoding="utf-8"))
    return {r["id"]: r for r in data["records"]}


fetch_catalog = catalog_index()

if __name__ == "__main__":
    main()
