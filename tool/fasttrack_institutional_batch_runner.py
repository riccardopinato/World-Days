#!/usr/bin/env python3
"""World Days Fast Track IA: bounded *research-only* multi-batch orchestration.

One call accepts independent donor intake batches of 0..50 records each.
The tool never validates remote content, approves a record or edits the catalog.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fasttrack_institutional_intake import inspect, normalized

ROOT = Path(__file__).resolve().parents[1]
LANGS = ("en", "it", "es", "fr", "de", "pt")
MAX_BATCHES = 100
MAX_WORKERS = 8


def _load_batch(path: Path) -> dict:
    obj = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(obj, dict):
        raise ValueError("the input must be a JSON object")
    return obj


def evaluate(inputs: list[tuple[str, dict]], canonical: list[dict],
             market_codes: set[str], workers: int = 2) -> dict:
    """One deterministic report; batch failures are isolated and never promoted."""
    if not 1 <= len(inputs) <= MAX_BATCHES:
        raise ValueError("the run requires 1..100 bounded batch files")
    if not 1 <= workers <= MAX_WORKERS:
        raise ValueError("workers must be between 1 and 8")
    names = [name for name, _ in inputs]
    if len(set(names)) != len(names):
        raise ValueError("duplicate batch input files")
    ordered = sorted(inputs, key=lambda x: x[0])

    def process(entry: tuple[str, dict]) -> dict:
        name, batch = entry
        try:
            answer = inspect(batch, canonical, market_codes)
            answer["input"] = name
            return answer
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            return {
                "input": name, "batchId": batch.get("batchId") if isinstance(batch, dict) else None,
                "recordCount": 0, "records": [], "researchReviewable": 0,
                "blocked": 0, "batchStatus": "BLOCKED_BATCH",
                "batchError": type(exc).__name__ + ": " + str(exc)[:240],
            }

    # Thread count is explicitly bounded. Order of futures does not alter results.
    with ThreadPoolExecutor(max_workers=workers) as pool:
        batches = list(pool.map(process, ordered))

    # A per-file donor validator cannot see records in *other* files; this stage
    # screens all proposed IDs and Unicode-normalized titles/aliases together.
    id_owners: dict[str, set[tuple[int, int]]] = defaultdict(set)
    name_owners: dict[str, set[tuple[int, int]]] = defaultdict(set)
    rows: dict[tuple[int, int], dict] = {}
    for batch_idx, (_, original) in enumerate(ordered):
        if batches[batch_idx].get("batchStatus") == "BLOCKED_BATCH":
            continue
        for row_idx, source in enumerate(original["records"]):
            address = (batch_idx, row_idx)
            rows[address] = source
            if isinstance(source.get("id"), str):
                id_owners[source["id"]].add(address)
            aliases = source.get("aliases", [])
            aliases = aliases if isinstance(aliases, list) else []
            for name in [source.get("canonicalTitleEn"), *aliases]:
                key = normalized(name)
                if key:
                    name_owners[key].add(address)
    for (batch_idx, row_idx), source in rows.items():
        result = batches[batch_idx]["records"][row_idx]
        blockers = set(result.get("blockers", []))
        address = (batch_idx, row_idx)
        source_id = source.get("id")
        if isinstance(source_id, str) and len(id_owners.get(source_id, ())) > 1:
            blockers.add("CROSS_BATCH_DUPLICATE_ID")
        aliases = source.get("aliases", [])
        aliases = aliases if isinstance(aliases, list) else []
        if any(len(name_owners.get(normalized(name), ())) > 1
               for name in [source.get("canonicalTitleEn"), *aliases]
               if normalized(name)):
            blockers.add("CROSS_BATCH_TITLE_ALIAS_COLLISION")
        if blockers:
            result["status"] = "BLOCKED"
        result["blockers"] = sorted(blockers)

    valid = [b for b in batches if b.get("batchStatus") != "BLOCKED_BATCH"]
    for batch in valid:
        batch["researchReviewable"] = sum(r["status"] == "RESEARCH_REVIEWABLE" for r in batch["records"])
        batch["blocked"] = len(batch["records"]) - batch["researchReviewable"]
        batch["batchStatus"] = "RESEARCH_REPORT_ONLY"
    invalid = len(batches) - len(valid)
    return {
        "schemaVersion": 1,
        "mode": "WORLD_DAYS_FASTTRACK_IA_MULTI_BATCH_RESEARCH_ONLY",
        "batchCount": len(batches),
        "invalidBatches": invalid,
        "recordCount": sum(b["recordCount"] for b in valid),
        "researchReviewable": sum(b["researchReviewable"] for b in valid),
        "blocked": sum(b["blocked"] for b in valid),
        "crossBatchIdCollisions": sum(
            len(addresses) for addresses in id_owners.values() if len(addresses) > 1
        ),
        "publicationAuthorized": False, "humanCertified": False,
        "runtimeChanged": False, "sourceClaimsIndependentlyVerified": False,
        "langsExpected": list(LANGS),
        "batches": batches,
        "disclaimer": "Supplied URLs and dates are not independently verified. Research reviewable never authorizes catalog or story publication.",
    }


def market_codes_from_text(text: str) -> set[str]:
    """Reuse the donor's market-code parser in a directly testable helper."""
    return set(re.findall(r"MarketOption\('([A-Z]{2})'", text))


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inputs", type=Path, nargs="+", required=True,
                   help="1..100 existing JSON research batches, each at most 50 records")
    p.add_argument("--report", type=Path, required=True)
    p.add_argument("--workers", type=int, default=2)
    args = p.parse_args()
    if not 1 <= len(args.inputs) <= MAX_BATCHES:
        p.error("expected 1..100 intake input files")
    paths = [path.resolve() for path in args.inputs]
    if len(set(paths)) != len(paths):
        p.error("duplicate input file")
    catalog = ROOT / "assets/data/official_core.json"
    market = ROOT / "lib/core/market_options.dart"
    if not catalog.is_file() or not market.is_file():
        p.error("generated canonical catalog missing: run tool/build_dataset.py")
    source = _load_batch(catalog)
    existing_codes = market_codes_from_text(market.read_text(encoding="utf-8"))
    inputs = []
    for path in paths:
        try:
            batch = _load_batch(path)
        except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
            # Preserve the invalid file in an explicit batch-level HOLD.
            batch = {"schemaVersion": 0, "batchId": "invalid-input",
                     "count": 0, "records": [], "_failure": str(exc)[:160]}
        inputs.append((path.as_posix(), batch))
    result = evaluate(inputs, source["records"], existing_codes, args.workers)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(
        json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    print("FASTTRACK_MULTI_BATCH_RESEARCH_ONLY", json.dumps({
        key: result[key] for key in ("batchCount", "recordCount", "researchReviewable",
                                    "blocked", "invalidBatches", "publicationAuthorized")
    }, sort_keys=True))
    return 2 if result["invalidBatches"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
