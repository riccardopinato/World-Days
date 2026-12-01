#!/usr/bin/env bash
# Exact canonical build sequence mirrored from Development checks (Fast Track 3).
# Reconstructs all 947 original source records before 2+5 independently reviewed admissions.
# This is a generated source-owned pack, not a Play/Web release or offline meaning certification.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tool/market_wave04.py
python3 tool/market_wave06.py
python3 tool/market_wave07.py
python3 tool/market_wave08.py
python3 tool/market_wave09.py
python3 tool/market_wave10.py
python3 tool/market_wave11.py
python3 tool/market_wave12.py
python3 tool/market_wave13.py
python3 tool/build_dataset.py
python3 -m unittest discover -s tool -p test_stage_world_days_fasttrack_v2.py -v
python3 tool/validate_dataset.py
python3 tool/validate_wave06_generated.py
python3 tool/validate_wave07_generated.py
python3 tool/validate_wave08_generated.py
python3 tool/validate_wave09_generated.py
python3 tool/validate_wave10_generated.py
python3 tool/validate_wave11_generated.py
python3 tool/validate_wave12_generated.py
python3 tool/validate_wave13_generated.py
python3 tool/test_discover_eures_institutional.py
python3 tool/validate_eures_research_batch.py
python3 tool/triage_bulk_institutional.py
python3 tool/validate_institutional_100_research.py
python3 tool/validate_pr71_pr72_source_recovery.py
python3 -m unittest discover -s tests -p test_reconcile_seven_institutional_sources.py -v
python3 tool/reconcile_seven_institutional_sources.py
python3 -m unittest discover -s tests -p test_pr71_pr72_source_recovery.py -v
python3 tool/validate_institutional_wave05.py
python3 tool/validate_wave11_bulk_research.py
python3 tool/validate_wave11_wikidata_300.py
python3 tool/triage_wave11_wikidata_300.py
python3 tool/reconcile_wave11_goal_1111.py
python3 tool/probe_wikidata_recurring_days.py
python3 tool/build_editorial.py
python3 tool/editorial_1111_source_audit_queue.py
python3 tool/validate_editorial_1111_source_audit.py
python3 tool/editorial_research_handoff.py
python3 tool/editorial_origin_wave100.py
python3 tool/validate_editorial_origin_wave100.py
python3 tool/editorial_origin_completion_waves.py
python3 tool/validate_editorial_origin_completion_waves.py
python3 tool/validate_editorial_research_handoff.py
python3 tool/validate_173_editorial_review_queue.py
python3 tool/validate_ph_kr_ca_173_ai_editorial_certification.py
python3 tool/export_origin_block100_20261113.py
python3 tool/test_editorial_origin_completion_partial.py
python3 tool/build_origin_review_index.py
python3 tool/validate_origin_review_index.py
python3 tool/validate_origin_runtime_approval_gate.py
python3 tool/test_fasttrack_curated_428_qc.py
python3 tool/fasttrack_curated_428_qc.py
python3 tool/validate_editorial_origin_wave14_20261112.py
python3 tool/validate_editorial_origin_wave15_20261112.py
python3 tool/validate_editorial_origin_wave16_20261112.py
python3 tool/validate_editorial_origin_wave17_20261112.py
python3 tool/validate_editorial_origin_wave18_20261112.py
python3 tool/validate_editorial_origin_wave19_20261112.py
python3 tool/validate_editorial_origin_wave20_20261113.py
python3 tool/validate_editorial_origin_wave01_20261112.py
python3 tool/validate_editorial_origin_wave02_20261112.py
python3 tool/validate_editorial_origin_wave03_20261112.py
python3 tool/validate_editorial_origin_wave04_20261112.py
python3 tool/validate_editorial_origin_wave05_20261112.py
python3 tool/validate_origin_100_original_drafts_20261112.py
python3 tool/validate_editorial_batch.py
python3 tool/validate_editorial_wave03.py
python3 tool/validate_country_editorial_candidates.py
python3 tool/validate_country_wave02_editorial.py
python3 tool/validate_editorial_candidates_25_locales.py
python3 tool/market_coverage.py
python3 tool/validate_editorial.py
python3 tool/build_editorial_locales.py
python3 tool/validate_editorial_locales.py
python3 tool/publish_ai_173_editorial.py
python3 tool/validate_ai_173_publication.py
python3 tool/publish_prepared_sixlocale_87.py
python3 tool/publish_pr119_recovered_three.py
python3 tool/validate_prepared_485_reachability.py
python3 tool/test_ai_183_corpus.py
python3 tool/publish_ai_183_translations.py
python3 tool/validate_ai_183_translations.py
python3 tool/publish_fasttrack_wave21_first5.py
python3 tool/validate_fasttrack_wave21_first5.py
python3 tool/fasttrack_parallel_604_contextual.py
python3 tool/validate_fasttrack_parallel_604.py
python3 tool/audit_origin_604_evidence.py
python3 tool/publish_source_grounded_origin_12.py
python3 tool/validate_origin_enrichment_12.py
python3 tool/queue_remaining_592_origins.py
python3 tool/curate_catalog_scope_153.py
python3 tool/validate_catalog_scope_153.py
python3 tool/curate_royal_personal_11.py
python3 tool/apply_market_title_213_localizations.py
python3 tool/apply_ph_ncca_title_43.py
python3 tool/validate_royal11_and_title213.py
python3 tool/apply_remaining_103_market_titles.py
python3 tool/validate_remaining_103_titles.py
python3 tool/apply_korean_50_and_de_title.py
python3 tool/validate_final_titles_947.py
python3 tool/audit_final_title_fallbacks.py
python3 tool/queue_curated_428_origins.py
python3 tool/promote_curated_428_fasttrack_reviewed.py
python3 tool/validate_fasttrack_curated_428_promotion.py
python3 tool/promote_curated_428_fasttrack_batch.py
python3 tool/validate_fasttrack_curated_428_batch.py
python3 tool/promote_curated_428_fasttrack_prepared85.py
python3 tool/validate_fasttrack_prepared85.py
python3 tool/validate_curated_428_unwritten_fasttrack_blocks.py
python3 -m unittest discover -s tests -p 'test_audit_fasttrack_queue_sources.py'
python3 tool/audit_fasttrack_queue_sources.py
python3 tool/promote_curated_428_fasttrack_wave01.py
python3 tool/validate_fasttrack_wave01.py
python3 tool/promote_curated_428_fasttrack_wave01_batch02.py
python3 tool/validate_fasttrack_wave01_batch02.py
python3 tool/promote_curated_428_fasttrack_wave01_batch03.py
python3 tool/validate_fasttrack_wave01_batch03.py
python3 tool/promote_curated_428_fasttrack_wave01_batch04.py
python3 tool/validate_fasttrack_wave01_batch04.py
python3 tool/promote_curated_428_fasttrack_wave01_batch05.py
python3 tool/validate_fasttrack_wave01_batch05.py
python3 tool/promote_curated_428_fasttrack_wave01_batch06.py
python3 tool/validate_fasttrack_wave01_batch06.py
python3 tool/promote_curated_428_fasttrack_wave01_batch07.py
python3 tool/validate_fasttrack_wave01_batch07.py
python3 tool/promote_curated_428_fasttrack_wave01_batch08.py
python3 tool/validate_fasttrack_wave01_batch08.py
python3 tool/promote_curated_428_fasttrack_wave01_batch09.py
python3 tool/validate_fasttrack_wave01_batch09.py
python3 tool/promote_curated_428_fasttrack_wave01_batch10.py
python3 tool/validate_fasttrack_wave01_batch10.py
python3 tool/promote_curated_428_fasttrack_wave01_batch11.py
python3 tool/validate_fasttrack_wave01_batch11.py
python3 tool/promote_curated_428_fasttrack_wave01_batch12_13.py
python3 tool/validate_fasttrack_wave01_batch12_13.py
python3 tool/promote_curated_428_fasttrack_wave01_batch14.py
python3 tool/validate_fasttrack_wave01_batch14.py
python3 tool/promote_curated_428_fasttrack_wave01_batch15.py
python3 tool/validate_fasttrack_wave01_batch15.py
python3 tool/promote_curated_428_fasttrack_cohort03_batch16.py
python3 tool/validate_fasttrack_cohort03_batch16.py
python3 tool/promote_curated_428_fasttrack_cohort03_batch17.py
python3 tool/validate_fasttrack_cohort03_batch17.py
python3 tool/promote_curated_428_fasttrack_cohort03_batch18.py
python3 tool/validate_fasttrack_cohort03_batch18.py
python3 tool/promote_curated_428_fasttrack_cohort03_batch19.py
python3 tool/validate_fasttrack_cohort03_batch19.py
python3 tool/promote_curated_428_fasttrack_bulk_v1.py --publish
python3 tool/validate_fasttrack_bulk_v1.py
python3 -m unittest discover -s tests -p test_world_days_current_coverage.py -v
python3 tool/report_current_world_days_coverage.py
python3 tool/validate_qwen_institutional_four.py --runtime
python3 tool/validate_qwen_recovered_bulk.py --runtime
python3 -m unittest discover -s tests -p 'test_fasttrack_bulk_v2.py' -v
python3 -m unittest discover -s tests -p test_fasttrack_ia3_institutional_admission.py -v
python3 tool/publish_admitted_institutional_delta.py
python3 -m unittest discover -s tests -p test_fasttrack3_institutional_five_import.py -v
python3 tool/fasttrack3_promote_institutional_five.py --publish
python3 tool/fasttrack3_promote_institutional_five.py --verify
python3 -m unittest discover -s tests -p test_fasttrack3_originator_ten.py -v
python3 tool/fasttrack3_originator_ten.py --publish
python3 tool/fasttrack3_originator_ten.py --verify
python3 -m unittest discover -s tests -p test_fasttrack3_primary_global41.py -v
python3 tool/fasttrack3_primary_global41.py --publish
python3 tool/fasttrack3_primary_global41.py --verify
python3 tool/build_content_pack.py
python3 tool/validate_content_pack.py
python3 -m unittest discover -s tests -p test_story_template_coverage.py -v
python3 -m unittest discover -s tests -p test_gold_story_translation_export.py -v
python3 tool/report_story_template_coverage.py
python3 tool/export_gold_story_translation_wave.py
python3 - <<'PY'
import json
from pathlib import Path
src=Path("assets/data")
records=json.loads((src/"official_core.json").read_text(encoding="utf-8"))["records"]
receipt=json.loads(Path("reports/fasttrack3_institutional_five/consumer_runtime_import.json").read_text(encoding="utf-8"))
first=json.loads(Path("reports/fasttrack_ia3_unesco_two_runtime_admission.json").read_text(encoding="utf-8"))
assert len(records)==1005 and first["newAdmitted"]==2
next_wave=json.loads(Path("reports/fasttrack3_originator_ten_runtime.json").read_text(encoding="utf-8"))
assert next_wave["integratedNew"]==10 and next_wave["held"]==1
global41=json.loads(Path("reports/fasttrack3_primary_global41_runtime.json").read_text(encoding="utf-8"))
assert global41["integratedNew"]==41 and global41["runtimeCountAfter"]==1005
assert global41["visibleRuntimeCount"]==1001 and global41["sixLocaleStories"]==246
assert receipt["integratedNew"]==5 and receipt["sixLocaleStories"]==30
assert receipt["runtimeCountAfter"]==954
for lang in ("en","it","es","fr","de","pt"):
    rows=json.loads((src/f"editorial_{lang}.json").read_text(encoding="utf-8"))["entries"]
    assert len(rows)==1005
print("FASTTRACK3_ANDROID_BUNDLED_1005_FIFTYEIGHT_NEW_IDS_348_LOCALES")
PY
