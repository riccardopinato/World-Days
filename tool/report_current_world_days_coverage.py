#!/usr/bin/env python3
"""Read-only, exact-runtime World Days editorial coverage truth for 428-cohort.

Do not infer completion from old ROADMAP notes, PR manifests or green CI alone.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_bulk_runtime_import.json"
SCOPE = ROOT / "data/editorial/reviews/curated428_final_scope_decisions_20261130.json"
MANIFEST = ROOT / "data/editorial/reviews/fasttrack_bulk_manifest_v1.json"
OUT = ROOT / "build/world_days_current_editorial_coverage.json"


def coverage(runtime: dict, scope: dict, manifest: dict) -> dict:
    if scope.get("mode") != "WORLD_DAYS_CURATED428_FINAL_SCOPE_DECISIONS":
        raise ValueError("invalid scope decision ledger")
    excluded = scope.get("excludedFromUserVisibleCatalog")
    if not isinstance(excluded, list) or len(excluded) != 4 or len(set(excluded)) != 4:
        raise ValueError("scope must explicitly retain four distinct excluded IDs")
    if scope.get("excludedCount") != 4 or scope.get("sourceDatasetsPreserved") is not True:
        raise ValueError("scope ledger evidence missing")
    if runtime.get("mode") != "WORLD_DAYS_CUMULATIVE_FASTTRACK_BULK_V1":
        raise ValueError("not a post-import runtime report")
    if manifest.get("contentPackVersion") != runtime.get("contentPackVersion"):
        raise ValueError("runtime content pack not aligned to source manifest")
    cohort, catalog, initial_rich = 428, 947, 519
    eligible = cohort - len(excluded)
    imported = runtime.get("newTotalIntegrated")
    contextual = runtime.get("contextualAfter")
    rich = runtime.get("richEditorialAfter")
    if not all(type(v) is int for v in (imported, contextual, rich)):
        raise ValueError("integer runtime totals required")
    if (not 0 <= imported <= eligible or
        rich != initial_rich + imported or
        contextual != cohort - imported or
        rich + contextual != catalog):
        raise ValueError("inconsistent runtime editorial totals")
    return {
        "schemaVersion": 1, "mode": "WORLD_DAYS_READ_ONLY_POST_IMPORT_TRUTH",
        "sourceCatalogCount": 1111, "baseConsumerCatalogCount": catalog,
        "catalogVisibleAfterScopeExclusion": catalog - len(excluded),
        "excludedHistoricalPersonalOrAuthorityConflict": len(excluded),
        "excludedIds": sorted(excluded),
        "historicalOriginCohort": cohort, "eligibleInScope": eligible,
        "integratedOriginSpecific": imported,
        "contextualIncludingExcluded": contextual,
        "eligibleStillContextual": contextual - len(excluded),
        "richEditorialInBundleBeforeVisibilityFilter": rich,
        "locales": ["en", "it", "es", "fr", "de", "pt"],
        "contentPackVersion": runtime["contentPackVersion"],
        "runtimeReceiptSource": "reports/editorial_curated_428_origin_research/fasttrack_bulk_runtime_import.json",
        "editorialQAIsNotHumanCertification": True,
        "storeReleased": False,
        "sourceClaimsIndependentlyVerifiedByThisTool": False,
    }


def main() -> None:
    load = lambda path: json.loads(path.read_text(encoding="utf-8"))
    report = coverage(load(RUNTIME), load(SCOPE), load(MANIFEST))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                   encoding="utf-8")
    print("WORLD_DAYS_CURRENT_COVERAGE", json.dumps({
        x: report[x] for x in ("baseConsumerCatalogCount", "historicalOriginCohort",
                               "integratedOriginSpecific", "eligibleStillContextual",
                               "excludedHistoricalPersonalOrAuthorityConflict",
                               "contentPackVersion")
    }, sort_keys=True))


if __name__ == "__main__":
    main()
