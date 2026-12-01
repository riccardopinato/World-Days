#!/usr/bin/env python3
"""Read-only WHO/UNESCO recovered source reconciliation against generated catalog.

The archive lists seven source/date leads, NOT seven new canonical observances.
Never promote, declare officiality or generate translations from this report.
"""
from __future__ import annotations

import json
from pathlib import Path
from fasttrack_institutional_intake import day, normalized

ROOT = Path(__file__).resolve().parents[1]
WHO = ROOT / "data/research/WHO_PRIMARY_FIVE_SOURCE_AUDIT_20261110.json"
UNESCO = ROOT / "data/research/UNESCO_PRIMARY_SOURCE_AUDIT_20261110.json"
CATALOG = ROOT / "assets/data/official_core.json"
OUT = ROOT / "build/recovered_seven_institutional_reconciliation.json"


def vectors(row: dict) -> dict:
    kind = row["rule"]
    if kind == "FIXED_DATE":
        rule = {"kind": kind, "month": row["month"], "day": row["day"]}
    elif kind == "LAST_WEEKDAY":
        rule = {"kind": kind, "month": row["month"], "weekday": row["day"]}
    elif kind == "NTH_WEEKDAY":
        rule = {"kind": kind, "month": row["month"], "weekday": row["day"], "occurrence": 1}
    else:
        raise ValueError("unsupported source recurrence kind")
    return {str(year): day(rule, year) for year in (2026, 2027, 2028)}


def reconcile(sources: list[tuple[str, dict]], canonical: list[dict]) -> dict:
    owners: dict[str, set[str]] = {}
    for entry in canonical:
        keys = [entry["canonicalTitleEn"], *entry.get("aliases", [])]
        for label in keys:
            key = normalized(label)
            if key:
                owners.setdefault(key, set()).add(entry["id"])
    rows = []
    observed = set()
    for institution, item in sources:
        name = item["name"]
        key = normalized(name)
        if not key or key in observed:
            raise ValueError("duplicate or empty institutional lead")
        observed.add(key)
        if item.get("status") != "SOURCE_DATE_AUTHENTICATED_NOT_MERGED":
            raise ValueError("source archive status must remain non-promoted")
        ids = sorted(owners.get(key, ()))
        rows.append({
            "name": name, "institution": institution,
            "source": item["source"],
            "dateVectors": vectors(item),
            "canonicalMatchingIds": ids,
            "status": "EXISTING_TITLE_OR_ALIAS_REVIEW" if ids
                      else "SOURCE_LEAD_REQUIRES_INDEPENDENT_IDENTITY_REVIEW",
            "sourceResearchOnly": True,
            "publicationAuthorized": False,
            "storyPublishedByThisTool": False,
        })
    return {
        "schemaVersion": 1,
        "mode": "WORLD_DAYS_WHO_UNESCO_7_RESEARCH_RECONCILIATION",
        "leadCount": len(rows),
        "matchingCanonicalTitles": sum(bool(r["canonicalMatchingIds"]) for r in rows),
        "unmatchedSourceLeads": sum(not r["canonicalMatchingIds"] for r in rows),
        "catalogUpdated": False, "publicationAuthorized": False,
        "remoteSourcesVerifiedByScript": False, "humanCertified": False,
        "records": rows,
    }


def main() -> None:
    load = lambda file: json.loads(file.read_text(encoding="utf-8"))
    who, unesco, catalog = load(WHO), load(UNESCO), load(CATALOG)
    if (who.get("count") != 5 or unesco.get("count") != 2 or
        who.get("institution") != "WHO" or unesco.get("institution") != "UNESCO"):
        raise ValueError("seven-source provenance ledger changed")
    result = reconcile(
        [("WHO", x) for x in who["records"]] +
        [("UNESCO", x) for x in unesco["records"]],
        catalog["records"],
    )
    if result["leadCount"] != 7:
        raise ValueError("incomplete institution recovery")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    print("INSTITUTIONAL_SEVEN_NO_PUBLISH", json.dumps({
        key: result[key] for key in ("leadCount", "matchingCanonicalTitles", "unmatchedSourceLeads",
                                    "catalogUpdated", "publicationAuthorized")
    }, sort_keys=True))


if __name__ == "__main__":
    main()
