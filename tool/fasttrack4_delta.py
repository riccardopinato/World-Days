#!/usr/bin/env python3
"""Fast Track 4: fail-closed source delta and per-locale SHA256 inventory.

FAST is limited to research-only curated source JSONs. It never approves
publication or substitutes for the full, exact-head release validation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANGS = ("en", "it", "es", "fr", "de", "pt")
SAFE = re.compile(
    r"^data/editorial/waves/curated_428_wave0[12]_sources/[A-Za-z0-9_.-]+\.json$"
)
VERSION = "fasttrack4-delta-v1"


def git(*args: str) -> bytes:
    return subprocess.check_output(["git", *args], cwd=ROOT, stderr=subprocess.PIPE)


def digest(value: object) -> str:
    value_bytes = json.dumps(value, sort_keys=True, ensure_ascii=False,
                             separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(value_bytes).hexdigest()


def read_at(revision: str, path: str) -> dict:
    raw = git("show", revision + ":" + path)
    if len(raw) > 2_000_000:
        raise ValueError("JSON_INPUT_TOO_LARGE")
    obj = json.loads(raw.decode("utf-8"))
    if not isinstance(obj, dict):
        raise ValueError("JSON_OBJECT_REQUIRED")
    return obj


def check_record(item: dict) -> None:
    if item.get("schemaVersion") != 1:
        raise ValueError("SCHEMA_VERSION_UNSUPPORTED")
    if not isinstance(item.get("id"), str) or not item["id"].strip():
        raise ValueError("MISSING_CANONICAL_ID")
    if item.get("runtimeRichEditorialApproved") is not False:
        raise ValueError("RESEARCH_PUBLICATION_BOUNDARY")
    narratives = item.get("narratives")
    if not isinstance(narratives, dict) or set(narratives) != set(LANGS):
        raise ValueError("SIX_LOCALES_REQUIRED")
    if any(not isinstance(narratives[k], str) or len(narratives[k].strip()) < 50
           for k in LANGS):
        raise ValueError("EMPTY_OR_SHORT_LOCALIZED_NARRATIVE")
    evidence = item.get("sourceEvidence")
    if not isinstance(evidence, list) or not evidence:
        raise ValueError("SOURCE_EVIDENCE_REQUIRED")
    for e in evidence:
        if not isinstance(e, dict) or not isinstance(e.get("url"), str) \
                or not e["url"].startswith(("https://", "http://")) \
                or not isinstance(e.get("claim"), str) or not e["claim"].strip():
            raise ValueError("MALFORMED_SOURCE_EVIDENCE")


def inspect(base: str, head: str) -> dict:
    report = {"schemaVersion": 1, "engineVersion": VERSION,
              "base": base, "head": head, "mode": "FULL",
              "reason": "", "changedFiles": [], "changedIds": [],
              "changedLocales": [], "sha256ByIdLocale": {},
              "unchangedLocaleFingerprints": 0,
              "reusedEditorialApprovals": False,
              "semanticOrSourceVerificationPerformed": False,
              "runtimePublished": False}
    if not base or not head:
        report["reason"] = "NO_COMPARABLE_PR_REVISIONS"
        return report
    try:
        git("cat-file", "-e", base + "^{commit}")
        git("cat-file", "-e", head + "^{commit}")
        if subprocess.run(["git", "merge-base", "--is-ancestor", base, head],
                          cwd=ROOT, check=False).returncode:
            report["reason"] = "BASE_NOT_ANCESTOR"
            return report
        raw = git("diff", "--name-status", "--no-renames", "-z", base, head)
    except (OSError, subprocess.CalledProcessError):
        report["reason"] = "GIT_DIFF_UNAVAILABLE"
        return report
    parts = raw.decode("utf-8").split("\0")
    if parts and parts[-1] == "":
        parts.pop()
    if not parts or len(parts) % 2:
        report["reason"] = "EMPTY_OR_UNPARSEABLE_CHANGESET"
        return report
    changes = list(zip(parts[::2], parts[1::2]))
    if any(status not in ("A", "M") or not SAFE.fullmatch(path)
           for status, path in changes):
        report["reason"] = "NON_EDITORIAL_OR_RISKY_CHANGE"
        report["changedFiles"] = [{"status": status, "path": path}
                                  for status, path in changes]
        return report
    seen = set()
    for status, path in changes:
        try:
            after = read_at(head, path)
            check_record(after)
            if status == "M":
                before = read_at(base, path)
                check_record(before)
                if before["id"] != after["id"]:
                    raise ValueError("CANONICAL_ID_CHANGED")
                stable_fields = set(after) | set(before)
                stable_fields.discard("narratives")
                if any(before.get(k) != after.get(k) for k in stable_fields):
                    report["reason"] = "CANONICAL_OR_SOURCE_EVIDENCE_CHANGED"
                    report["changedFiles"].append({"status": status, "path": path})
                    return report
            else:
                before = None
        except (ValueError, json.JSONDecodeError, UnicodeDecodeError,
                subprocess.CalledProcessError) as exc:
            report["reason"] = "INVALID_EDITORIAL_SOURCE: " + str(exc)
            report["changedFiles"].append({"status": status, "path": path})
            report["mode"] = "BLOCKED"
            return report
        rid = after["id"]
        if rid in seen:
            report["mode"] = "BLOCKED"
            report["reason"] = "DUPLICATE_ID_IN_CHANGESET: " + rid
            return report
        seen.add(rid)
        changed = []
        report["sha256ByIdLocale"][rid] = {}
        for lang in LANGS:
            new_hash = digest({"version": VERSION, "id": rid, "locale": lang,
                               "text": after["narratives"][lang]})
            report["sha256ByIdLocale"][rid][lang] = new_hash
            if before is not None and before["narratives"][lang] == after["narratives"][lang]:
                report["unchangedLocaleFingerprints"] += 1
            else:
                changed.append(lang)
                report["changedLocales"].append({"id": rid, "locale": lang})
        report["changedFiles"].append({"status": status, "path": path,
                                       "id": rid, "locales": changed,
                                       "recordSha256": digest(after)})
        report["changedIds"].append(rid)
    report["mode"] = "FAST"
    report["reason"] = "RESEARCH_ONLY_LOCALE_DELTA"
    return report


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--base", default="")
    p.add_argument("--head", default="")
    p.add_argument("--report", default="build/fasttrack4_delta.json")
    p.add_argument("--github-output", action="store_true")
    args = p.parse_args()
    result = inspect(args.base, args.head)
    dest = ROOT / args.report
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(result, ensure_ascii=False, sort_keys=True,
                               indent=2) + "\n", encoding="utf-8")
    if args.github_output and os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as o:
            o.write("mode=" + result["mode"] + "\n")
    print("FASTTRACK4_DELTA " + json.dumps(
        {k: result[k] for k in ("mode", "reason", "changedIds",
                                "unchangedLocaleFingerprints")}, ensure_ascii=False))
    if result["mode"] == "BLOCKED":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
