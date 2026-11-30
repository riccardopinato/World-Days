#!/usr/bin/env python3
"""Independent, cumulative six-locale runtime and SHA provenance gate."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "assets/data"
R = ROOT / "reports/editorial_curated_428_origin_research"
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
m = load(ROOT / "data/editorial/reviews/fasttrack_bulk_manifest_v1.json")
x = load(R / "fasttrack_bulk_runtime_import.json")
assert x["mode"] == m["mode"] == "WORLD_DAYS_CUMULATIVE_FASTTRACK_BULK_V1"
assert x["contentPackVersion"] == m["contentPackVersion"]
recovery = load(ROOT / "data/editorial/reviews/curated428_outside_queue_research_3_20261130.json")
allowed_sources = m["records"] + recovery["records"]
assert x["sourceDossiers"] == len(allowed_sources) == x["integratedNew"] + x["heldNew"]
assert x["sixLocaleTexts"] == 6 * x["sourceDossiers"]
assert x["previouslyIntegrated"] == 222
assert x["newTotalIntegrated"] == 222 + x["integratedNew"]
assert x["richEditorialAfter"] == 741 + x["integratedNew"]
assert x["contextualAfter"] == 206 - x["integratedNew"]
assert len(x["decisions"]) == x["sourceDossiers"]
assert len(set(d["id"] for d in x["decisions"])) == x["sourceDossiers"]
assert {d["id"] for d in x["decisions"] if d["outcome"] == "AI_EDITORIAL_REVIEWED_READY_FOR_APP_IMPORT"} == set(x["integratedIds"])
assert x["humanSignoff"] is False and x["physicalRelease"] is False
core = load(A / "official_core.json")
assert len(core["records"]) == 947 and core["datasetVersion"] == m["contentPackVersion"]
order = None
for loc in ("en", "it", "es", "fr", "de", "pt"):
    doc = load(A / f"editorial_{loc}.json")
    entries = doc["entries"]
    ids = [e["observanceId"] for e in entries]
    assert len(ids) == len(set(ids)) == doc["entryCount"] == 947
    assert doc["datasetVersion"] == m["contentPackVersion"]
    assert sum(e["status"] == "AI_CONTEXTUAL_SIX_LOCALE" for e in entries) == x["contextualAfter"]
    if order is not None:
        assert order == ids
    order = ids
    by_id = {e["observanceId"]: e for e in entries}
    for oid in x["integratedIds"]:
        row = by_id[oid]
        assert row["status"] == "AI_SOURCE_REVIEWED_SIX_LOCALE"
        assert len(row["origin"].strip()) >= 165 and row["institutionalSourceUrls"]
        p = row["aiEditorialProvenance"]
        assert p["reviewLevel"] == "AI_EDITORIAL_REVIEWED" and not p["humanSignoff"]
        assert p["sourceResearchBlobSha"] in {i["sourceBlobSha"] for i in allowed_sources if i["id"] == oid}
print("FASTTRACK_BULK_SIX_LOCALE_PASS", x["integratedNew"], "integrated;", x["heldNew"], "HOLD")
