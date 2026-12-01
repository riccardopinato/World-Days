#!/usr/bin/env python3
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "web" / "content"
manifest_path = OUT / "manifest.json"

if not manifest_path.exists():
    raise SystemExit("missing web/content/manifest.json")

manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
assert manifest["schemaVersion"] == 1
assert manifest["packId"] == "world-days-catalog"
assert manifest["kind"] == "catalog"
assert 0 < int(manifest["sizeBytes"]) <= 16 * 1024 * 1024
assert re.fullmatch(r"[0-9a-f]{64}", manifest["sha256"])

uri = urlparse(manifest["payloadUrl"])
assert uri.scheme == "https"
assert uri.netloc == "riccardopinato.github.io"
assert uri.query == ""
assert uri.fragment == ""
assert uri.path.startswith("/World-Days/content/")
filename = Path(uri.path).name
assert re.fullmatch(r"world-days-content-[A-Za-z0-9._-]+\.json", filename)
assert uri.path == f"/World-Days/content/{filename}"
payload_path = OUT / filename
assert payload_path.exists(), payload_path
payload_bytes = payload_path.read_bytes()

assert len(payload_bytes) == manifest["sizeBytes"]
assert hashlib.sha256(payload_bytes).hexdigest() == manifest["sha256"]

payload = json.loads(payload_bytes.decode("utf-8"))
assert payload["schemaVersion"] == 1
assert payload["packId"] == manifest["packId"]
assert payload["version"] == manifest["version"]

files = payload["files"]
required = {
    "official_core.json",
    "occurrences_2026.json",
    "editorial_en.json",
    "editorial_it.json",
    "editorial_es.json",
    "editorial_fr.json",
    "editorial_de.json",
    "editorial_pt.json",
}
assert set(files) == required

seed = files["official_core.json"]
records = seed["records"]
assert seed["datasetVersion"] == manifest["version"]
assert records
ids = [item["id"] for item in records]
assert len(ids) == len(set(ids))
known = set(ids)
for record in records:
    assert record.get("sources"), ("missing sources", record.get("id"))
    assert str(record.get("lastVerifiedAt") or "").strip(), (
        "missing lastVerifiedAt",
        record.get("id"),
    )
    assert record.get("recurrenceRules"), ("missing recurrence rules", record.get("id"))
    for source in record["sources"]:
        assert str(source.get("url") or "").strip(), (
            "missing source URL",
            record.get("id"),
        )
        assert str(source.get("verifiedAt") or "").strip(), (
            "missing source verifiedAt",
            record.get("id"),
        )

admission_report_path = ROOT / "reports/fasttrack_ia3_unesco_two_runtime_admission.json"
assert admission_report_path.exists(), "mandatory source-reviewed admission receipt absent"
admission_report = json.loads(admission_report_path.read_text(encoding="utf-8"))
assert admission_report["mode"] == "FASTTRACK_IA3_EXPLICIT_INSTITUTIONAL_ADMISSION"
assert admission_report["newAdmitted"] == 2
assert admission_report["baseConsumerCatalogCount"] == 949
assert admission_report["visibleAfterScopeExclusion"] == 945
assert set(admission_report["newIds"]) == {
    "world-greek-language-day", "international-taijiquan-day"}
assert set(admission_report["newIds"]) <= known
# #267 is the immutable 947->949 first admission. The five WHO/UNESCO
# observances are a separate second admission with independent source review.
five_path = ROOT / "reports/fasttrack3_institutional_five/consumer_runtime_import.json"
assert five_path.is_file(), "missing second-cohort runtime import"
five = json.loads(five_path.read_text(encoding="utf-8"))
assert five["mode"] == "FASTTRACK3_INSTITUTIONAL_RUNTIME_IMPORT_AFTER_APP_DOMAIN_QA"
assert five["previousRuntimeCount"] == 949
assert five["runtimeCountAfter"] == 954
assert five["integratedNew"] == 5
assert five["sixLocaleStories"] == 30
assert five["contentPackVersion"] == "2026.12.01.2"
assert len(records) == 1005
originator_receipt_path = ROOT / "reports/fasttrack3_originator_ten_runtime.json"
assert originator_receipt_path.exists(), "originator cohort receipt missing"
originator = json.loads(originator_receipt_path.read_text(encoding="utf-8"))
assert originator["mode"] == "FASTTRACK3_ORIGINATOR_TEN_RUNTIME"
assert originator["researchLeads"] == 11 and originator["integratedNew"] == 10
assert originator["heldIds"] == ["international-cat-day"]
assert originator["previousRuntimeCount"] == 954
assert originator["runtimeCountAfter"] == 964
assert originator["visibleRuntimeCount"] == 960
assert originator["sixLocaleStories"] == 60
assert originator["contentPackVersion"] == "2026.12.01.3"
assert set(originator["newIds"]) <= known
assert not set(originator["newIds"]) & (set(five["newIds"]) | set(admission_report["newIds"]))
assert "international-cat-day" not in known
assert set(five["newIds"]) <= known
assert not set(five["newIds"]) & set(admission_report["newIds"])
global41_path = ROOT / "reports/fasttrack3_primary_global41_runtime.json"
assert global41_path.exists(), "mandatory 41-day originator admission receipt missing"
global41 = json.loads(global41_path.read_text(encoding="utf-8"))
assert global41["mode"] == "FASTTRACK3_PRIMARY_GLOBAL41_RUNTIME"
assert global41["previousRuntimeCount"] == 964
assert global41["runtimeCountAfter"] == 1005
assert global41["integratedNew"] == 41
assert global41["visibleRuntimeCount"] == 1001
assert global41["sixLocaleStories"] == 246
assert global41["researchLeads"] == 41 and global41["held"] == 0
assert global41["contentPackVersion"] == manifest["version"] == "2026.12.01.4"
assert len(global41["newIds"]) == 41
assert set(global41["newIds"]) <= known
assert not set(global41["newIds"]) & (set(originator["newIds"]) |
                                    set(five["newIds"]) |
                                    set(admission_report["newIds"]))
assert "international-cat-day" not in known
expected_editorial_count = 1005

occurrences = files["occurrences_2026.json"]["occurrences"]
assert all(item["observanceId"] in known for item in occurrences)

for locale in ("en", "it", "es", "fr", "de", "pt"):
    pack = files[f"editorial_{locale}.json"]
    entries = pack.get("entries", [])
    assert all(item["observanceId"] in known for item in entries)
    # Remote transport removes only the unused duplicate SHA/URL provenance,
    # never original source narratives or localized facts. Full metadata is
    # retained in the bundled generated editorials and Git review ledgers.
    bundled = json.loads((ROOT / f"assets/data/editorial_{locale}.json").read_text(encoding="utf-8"))
    assert len(bundled["entries"]) == len(entries) == expected_editorial_count
    fasttrack_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_runtime_import.json"
    additional_fasttrack = (
        json.loads(fasttrack_report.read_text(encoding="utf-8"))["aiReviewedAndAppBuildIntegrated"]
        if fasttrack_report.exists() else 0
    )
    bulk_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_bulk_c01_runtime_import.json"
    bulk_count = (
        json.loads(bulk_report.read_text(encoding="utf-8"))["batchAiEditorialReviewedIntegrated"]
        if bulk_report.exists() else 0
    )
    prepared85_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_prepared85_runtime_import.json"
    prepared85_count = (
        json.loads(prepared85_report.read_text(encoding="utf-8"))["fasttrackNewIntegrated"]
        if prepared85_report.exists() else 0
    )
    wave01_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_wave01_runtime_import.json"
    wave01_count = (
        json.loads(wave01_report.read_text(encoding="utf-8"))["aiReviewedIntegrated"]
        if wave01_report.exists() else 0
    )
    batch02_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_wave01_batch02_runtime_import.json"
    batch02_count = (
        json.loads(batch02_report.read_text(encoding="utf-8"))["integratedNew"]
        if batch02_report.exists() else 0
    )
    batch03_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_wave01_batch03_runtime_import.json"
    batch03_count = (
        json.loads(batch03_report.read_text(encoding="utf-8"))["integratedNew"]
        if batch03_report.exists() else 0
    )
    batch04_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_wave01_batch04_runtime_import.json"
    batch04_count = (
        json.loads(batch04_report.read_text(encoding="utf-8"))["integratedNew"]
        if batch04_report.exists() else 0
    )
    batch05_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_wave01_batch05_runtime_import.json"
    batch05_count = (
        json.loads(batch05_report.read_text(encoding="utf-8"))["integratedNew"]
        if batch05_report.exists() else 0
    )
    batch06_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_wave01_batch06_runtime_import.json"
    batch06_count = (
        json.loads(batch06_report.read_text(encoding="utf-8"))["integratedNew"]
        if batch06_report.exists() else 0
    )
    batch07_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_wave01_batch07_runtime_import.json"
    batch07_count = (
        json.loads(batch07_report.read_text(encoding="utf-8"))["integratedNew"]
        if batch07_report.exists() else 0
    )
    batch08_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_wave01_batch08_runtime_import.json"
    batch08_count = (
        json.loads(batch08_report.read_text(encoding="utf-8"))["integratedNew"]
        if batch08_report.exists() else 0
    )
    batch09_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_wave01_batch09_runtime_import.json"
    batch09_count = (
        json.loads(batch09_report.read_text(encoding="utf-8"))["integratedNew"]
        if batch09_report.exists() else 0
    )
    batch10_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_wave01_batch10_runtime_import.json"
    batch10_count = (
        json.loads(batch10_report.read_text(encoding="utf-8"))["integratedNew"]
        if batch10_report.exists() else 0
    )
    batch11_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_wave01_batch11_runtime_import.json"
    batch11_count = json.loads(batch11_report.read_text(encoding="utf-8"))["integratedNew"] if batch11_report.exists() else 0
    batch12_13_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_wave01_batch12_13_runtime_import.json"
    batch12_13_count = json.loads(batch12_13_report.read_text(encoding="utf-8"))["integratedNew"] if batch12_13_report.exists() else 0
    batch14_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_wave01_batch14_runtime_import.json"
    batch14_count = json.loads(batch14_report.read_text(encoding="utf-8"))["integratedNew"] if batch14_report.exists() else 0
    batch15_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_wave01_batch15_runtime_import.json"
    batch15_count = json.loads(batch15_report.read_text(encoding="utf-8"))["integratedNew"] if batch15_report.exists() else 0
    cohort03_batch16_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_cohort03_batch16_runtime_import.json"
    cohort03_batch16_count = json.loads(cohort03_batch16_report.read_text(encoding="utf-8"))["integratedNew"] if cohort03_batch16_report.exists() else 0
    cohort03_batch17_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_cohort03_batch17_runtime_import.json"
    cohort03_batch17_count = json.loads(cohort03_batch17_report.read_text(encoding="utf-8"))["integratedNew"] if cohort03_batch17_report.exists() else 0
    cohort03_batch18_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_cohort03_batch18_runtime_import.json"
    cohort03_batch18_count = json.loads(cohort03_batch18_report.read_text(encoding="utf-8"))["integratedNew"] if cohort03_batch18_report.exists() else 0
    cohort03_batch19_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_cohort03_batch19_runtime_import.json"
    cohort03_batch19_count = json.loads(cohort03_batch19_report.read_text(encoding="utf-8"))["integratedNew"] if cohort03_batch19_report.exists() else 0
    cumulative_report = ROOT / "reports/editorial_curated_428_origin_research/fasttrack_bulk_runtime_import.json"
    cumulative_count = json.loads(cumulative_report.read_text(encoding="utf-8"))["integratedNew"] if cumulative_report.exists() else 0
    assert sum("aiEditorialProvenance" in row for row in bundled["entries"]) == 446 + additional_fasttrack + bulk_count + prepared85_count + wave01_count + batch02_count + batch03_count + batch04_count + batch05_count + batch06_count + batch07_count + batch08_count + batch09_count + batch10_count + batch11_count + batch12_13_count + batch14_count + batch15_count + cohort03_batch16_count + cohort03_batch17_count + cohort03_batch18_count + cohort03_batch19_count + cumulative_count + five["integratedNew"] + originator["integratedNew"] + global41["integratedNew"]
    for row in bundled["entries"]:
        row.pop("aiEditorialProvenance", None)
    assert pack == bundled, ("remote_payload_drift", locale)
    assert all("aiEditorialProvenance" not in row for row in entries), locale

print(
    f"content pack validation ok: version={manifest['version']} "
    f"records={len(records)} occurrences={len(occurrences)}"
)
