#!/usr/bin/env python3
"""Audit canonical fast-track queues against source dossier files.

Read-only: source presence is NOT editorial approval or runtime integration.
Usage: python tool/audit_fasttrack_queue_sources.py [--json]
"""
import argparse
import json
import hashlib
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WAVES = ROOT / "data/editorial/waves"
SOURCE_DIRS = (
    WAVES / "curated_428_wave01_sources",
    WAVES / "curated_428_wave02_sources",
)
LOCALES = ("en", "it", "es", "fr", "de", "pt")


def canonical_id(data):
    for key in ("canonicalId", "observanceId", "canonical_id", "id"):
        value = data.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def audit():
    blocks = {}
    for number in (1, 2, 3):
        path = WAVES / f"curated_428_unwritten_fasttrack_block_0{number}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        ids = data["canonicalIds"]
        if len(ids) != data["count"] or len(ids) != len(set(ids)):
            raise ValueError(f"Invalid count or duplicate ID: {path}")
        blocks[number] = ids
    all_ids = [item for ids in blocks.values() for item in ids]
    overlaps = sorted(k for k, n in Counter(all_ids).items() if n > 1)
    if overlaps:
        raise ValueError(f"Overlapping canonical queues: {overlaps}")

    indexed = {}
    malformed = []
    source_blobs = {}
    for directory in SOURCE_DIRS:
        if not directory.is_dir():
            raise FileNotFoundError(directory)
        for path in sorted(directory.rglob("*.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                if not isinstance(data, dict):
                    raise ValueError("not a JSON object")
                identifier = canonical_id(data)
                if identifier is None:
                    malformed.append(str(path.relative_to(ROOT)))
                    continue
                relative = str(path.relative_to(ROOT))
                indexed.setdefault(identifier, []).append(relative)
                raw = path.read_bytes()
                source_blobs[relative] = hashlib.sha1(
                    b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw
                ).hexdigest()
            except (ValueError, UnicodeError) as error:
                malformed.append(f"{path.relative_to(ROOT)}: {error}")

    report = {
        "scope": "source-file presence only; NOT QA, HOLD, CI, or runtime certification",
        "queueCounts": {f"block0{n}": len(ids) for n, ids in blocks.items()},
        "queueUnique": len(set(all_ids)),
        "queueOverlap": overlaps,
        "sourceFilesWithCanonicalId": sum(map(len, indexed.values())),
        "sourceIds": len(indexed),
        "sourceGitBlobShaByPath": source_blobs,
        "sourcePathsByCanonicalId": {identifier: sorted(paths) for identifier, paths in sorted(indexed.items())},
        "malformedOrUnidentified": malformed,
        "blocks": {},
    }
    for number, ids in blocks.items():
        present = [identifier for identifier in ids if identifier in indexed]
        missing = [identifier for identifier in ids if identifier not in indexed]
        report["blocks"][f"block0{number}"] = {
            "sourcePresent": len(present),
            "sourceAbsent": len(missing),
            "missingIds": missing,
            "presentIds": present,
            "sourcePathsById": {identifier: sorted(indexed[identifier]) for identifier in present},
            "missingLanes4": {f"lane{i + 1}": missing[i::4] for i in range(4)},
            "duplicateSourceFiles": {
                identifier: indexed[identifier]
                for identifier in present if len(indexed[identifier]) > 1
            },
        }
    report["duplicateSourceFilesAll"] = {identifier: paths for identifier, paths in sorted(indexed.items()) if len(paths) > 1}
    report["sourceIdsOutsideQueues"] = sorted(set(indexed) - set(all_ids))
    report["totalSourceAbsentInQueues"] = sum(row["sourceAbsent"] for row in report["blocks"].values())
    report["totalSourcePresentInQueues"] = sum(row["sourcePresent"] for row in report["blocks"].values())
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    parser.add_argument("--strict", action="store_true", help="fail on malformed or duplicate source files")
    args = parser.parse_args()
    result = audit()
    duplicate_ids = sorted({identifier for row in result["blocks"].values() for identifier in row["duplicateSourceFiles"]})
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(result["scope"])
        print("Unique queue IDs:", result["queueUnique"])
        for name, row in result["blocks"].items():
            print(f"{name}: present={row['sourcePresent']} absent={row['sourceAbsent']}")
        print("Malformed/unidentified:", len(result["malformedOrUnidentified"]))
        print("Duplicate source IDs in queues:", len(duplicate_ids))
        print("Duplicate source IDs across all sources:", len(result["duplicateSourceFilesAll"]))
    if args.strict and (result["malformedOrUnidentified"] or result["duplicateSourceFilesAll"]):
        parser.exit(1, "Fast Track source inventory failed strict integrity gate\\n")


if __name__ == "__main__":
    main()
