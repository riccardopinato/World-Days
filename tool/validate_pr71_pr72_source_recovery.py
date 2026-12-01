#!/usr/bin/env python3
"""Fail-closed structural gate for source-index research salvaged from PR71/PR72.

Checks provenance form and date-rule interpretation. It does NOT certify
institutional origin, eligibility, or publication in World Days.
"""
import json
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
WHO = ROOT / "data/research/WHO_PRIMARY_FIVE_SOURCE_AUDIT_20261110.json"
UNESCO = ROOT / "data/research/UNESCO_PRIMARY_SOURCE_AUDIT_20261110.json"
HOLD = {"human_review", "automatic_UN_official_designation",
        "historical_introduction_other_than_source", "product_merge"}


def occurrence(row, year):
    kind, month, day = row["rule"], row["month"], row["day"]
    if kind == "FIXED_DATE":
        return date(year, month, day)
    if kind == "LAST_WEEKDAY":
        if (month, day) != (1, 7):
            raise ValueError("unexpected last-weekday rule; review institution-specific source")
        current = date(year, 2, 1) - timedelta(days=1)
        while current.isoweekday() != day:
            current -= timedelta(days=1)
        return current
    if kind == "NTH_WEEKDAY":
        if (month, day) != (11, 4):
            raise ValueError("unexpected first-weekday rule; review institution-specific source")
        current = date(year, month, 1)
        while current.isoweekday() != day:
            current += timedelta(days=1)
        return current
    raise ValueError("unapproved recurrence rule")


def validate(doc, institution, count):
    if (doc.get("schemaVersion") != 1
            or doc.get("institution") != institution
            or doc.get("count") != count
            or doc.get("certification") != "PRIMARY_SOURCE_DATE_AND_AUTHORITY_ONLY"
            or set(doc.get("notCertified", [])) != HOLD):
        raise ValueError("research-only source registry contract invalid")
    rows = doc.get("records", [])
    if len(rows) != count or len({r.get("name") for r in rows}) != count:
        raise ValueError("research source row count/identity mismatch")
    allowed = ({"FIXED_DATE": 4, "LAST_WEEKDAY": 1} if institution == "WHO"
               else {"FIXED_DATE": 1, "NTH_WEEKDAY": 1})
    rules = {kind: sum(row.get("rule") == kind for row in rows) for kind in allowed}
    if rules != allowed:
        raise ValueError("unexpected institution source date-rule mix")
    host = "www.who.int" if institution == "WHO" else "www.unesco.org"
    for row in rows:
        parsed = urlsplit(row.get("source", ""))
        if parsed.scheme != "https" or parsed.hostname != host:
            raise ValueError("original institution HTTPS source required")
        if (row.get("status") != "SOURCE_DATE_AUTHENTICATED_NOT_MERGED"
                or len(row.get("note", "")) < 35):
            raise ValueError("no release or unsupported-source claim permitted")
        for year in (2026, 2027, 2028):
            occurrence(row, year)
    return rows


def main():
    who = validate(json.loads(WHO.read_text(encoding="utf-8")), "WHO", 5)
    unesco = validate(json.loads(UNESCO.read_text(encoding="utf-8")), "UNESCO", 2)
    entries = who + unesco
    if len({r["name"] for r in entries}) != 7:
        raise ValueError("WHO/UNESCO audit contains duplicate names")
    school = next(row for row in unesco if row["rule"] == "NTH_WEEKDAY")
    if occurrence(school, 2026) != date(2026, 11, 5):
        raise ValueError("UNESCO first-Thursday recurrence mismatch")
    if occurrence(school, 2027) != date(2027, 11, 4):
        raise ValueError("UNESCO year shift mismatch")
    if occurrence(school, 2028) != date(2028, 11, 2):
        raise ValueError("UNESCO leap-year recurrence mismatch")
    print("PR71_PR72_RESEARCH_ONLY_PASS WHO=5 UNESCO=2 NO_RUNTIME_PUBLICATION")


if __name__ == "__main__":
    main()
