#!/usr/bin/env python3
"""Fast Track 3.0: 58 research targets from legacy 516-entry Tier-C source.

No network calls, no source verification, no publication and no new officiality.
The report highlights exact canonical name collisions; semantic/source QA is
required for every candidate, including those without an exact collision.
"""
from __future__ import annotations

import json
from pathlib import Path
from fasttrack_institutional_intake import normalized

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build/fasttrack_ia3_source58_screen.json"
IDS = tuple("discovery-" + number for number in "0001 0004 0005 0007 0008 0012 0032 0040 0041 0042 0045 0046 0050 0051 0054 0059 0060 0062 0066 0068 0069 0070 0072 0077 0079 0080 0101 0113 0120 0121 0152 0157 0158 0169 0208 0222 0250 0271 0273 0278 0288 0290 0292 0295 0300 0305 0309 0310 0327 0332 0333 0337 0375 0381 0389 0390 0403 0408".split())
assert len(IDS) == len(set(IDS)) == 58


def screen(discovery, catalog, translations):
    items = discovery.get("items")
    if not isinstance(items, list) or len(items) != discovery.get("candidateCount"):
        raise ValueError("unexpected discovery archive")
    by_id = {x["candidateId"]: x for x in items}
    if len(by_id) != len(items):
        raise ValueError("duplicate discovery IDs")
    title_index = {}
    for rec in catalog.get("records", []):
        names = [rec["canonicalTitleEn"], *rec.get("aliases", [])]
        names += list(rec.get("localizedTitles", {}).values())
        it = translations.get(rec["canonicalTitleEn"])
        if it:
            names.append(it)
        for label in names:
            key = normalized(label)
            if key:
                title_index.setdefault(key, set()).add(rec["id"])
    rows = []
    for cid in IDS:
        if cid not in by_id:
            raise ValueError(f"source ID missing: {cid}")
        item = by_id[cid]
        if item.get("status") != "DISCOVERY_UNVERIFIED" or item.get("possibleCanonicalIds"):
            raise ValueError(f"candidate not clean discovery-only: {cid}")
        titles = item.get("rawTitlesIt", [])
        if not titles or not all(isinstance(s, str) and s.strip() for s in titles):
            raise ValueError(f"missing Italian source title: {cid}")
        refs = item.get("sources", [])
        if not refs or any(s.get("sourceTier") not in
                               {"C_DISCOVERY", "B_INSTITUTIONAL"} for s in refs):
            raise ValueError(f"unsupported provenance in research queue: {cid}")
        duplicate = sorted({rid for label in titles
                            for rid in title_index.get(normalized(label), ())})
        rows.append({
            "researchId": cid,
            "italianSourceTitle": titles[0],
            "dateHint2026_NOT_VERIFIED": item.get("fixedDateHint2026"),
            "sourceTiers": sorted({x["sourceTier"] for x in refs}),
            "sourceRefsUnverified": refs,
            "exactCatalogTitleMatches": duplicate,
            "status": "HOLD_EXACT_CATALOG_NAME_COLLISION" if duplicate else
                      "HOLD_PRIMARY_SOURCE_AND_SEMANTIC_IDENTITY",
            "requiredBeforeAdmission": ["primary originator URL", "semantic dedup",
                "2026-2028 recurrence proof", "officiality classification",
                "EN master + five localized narratives", "editorial QA"],
            "publicationAuthorized": False,
        })
    return {
        "schemaVersion": 1, "mode": "FASTTRACK_IA3_SOURCE58_READ_ONLY",
        "sourceInventory": len(items), "researchTargets": len(rows),
        "exactNameCollisions": sum(bool(x["exactCatalogTitleMatches"]) for x in rows),
        "newDaysAdmitted": 0, "sixLocaleStoriesPublished": 0,
        "runtimeChanged": False, "publicationAuthorized": False,
        "remoteSourcesVerifiedByScript": False, "rows": rows,
    }


def main():
    def read(name):
        return json.loads((ROOT / name).read_text(encoding="utf-8"))
    report = screen(
        read("data/discovery/discovery_backlog.json"),
        read("assets/data/official_core.json"),
        read("data/titles/it.json")["titles"],
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    print("FASTTRACK_IA3_RESEARCH_ONLY", json.dumps({
        x: report[x] for x in ("researchTargets", "exactNameCollisions",
                               "newDaysAdmitted", "publicationAuthorized")
    }, sort_keys=True))


if __name__ == "__main__":
    main()
