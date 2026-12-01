#!/usr/bin/env bash
set -euo pipefail

# Never overwrite the source-verified Fast Track 3 generated app bundle.
# Development CI builds it before Flutter setup; manual Web/Android workflows
# may bootstrap platform files before they execute their full content pipeline.
# In the latter case the old generator is only a temporary scaffold input.
if [[ -f reports/fasttrack3_primary_global41_runtime.json ]]; then
  # The fully source-admitted 1005/1001 bundle supersedes older gate counts.
  python3 tool/fasttrack3_primary_global41.py --verify >/dev/null
  python3 tool/validate_content_pack.py >/dev/null
  echo "WORLD_DAYS_BOOTSTRAP_PRESERVED_1005_SOURCE_VERIFIED_BUNDLE"
elif [[ -f reports/fasttrack3_originator_ten_runtime.json ]]; then
  # The 964-record source-first pack supersedes the earlier 954-cohort count.
  # Verify the latest exact receipt without re-running the old 954-only gate.
  python3 tool/fasttrack3_originator_ten.py --verify >/dev/null
  python3 tool/validate_content_pack.py >/dev/null
  echo "WORLD_DAYS_BOOTSTRAP_PRESERVED_964_SOURCE_VERIFIED_BUNDLE"
elif [[ -f reports/fasttrack3_institutional_five/consumer_runtime_import.json ]]; then
  python3 tool/fasttrack3_promote_institutional_five.py --verify >/dev/null
  python3 tool/validate_content_pack.py >/dev/null
  echo "WORLD_DAYS_BOOTSTRAP_PRESERVED_VERIFIED_FASTTRACK3_BUNDLE"
else
  echo "WORLD_DAYS_BOOTSTRAP_PRECONTENT_SCAFFOLD: full source import must run before release"
  python3 tool/build_dataset.py >/dev/null
  python3 tool/build_editorial.py >/dev/null
  # Required by pubspec.yaml for Web, QA, production and local entry points.
  python3 tool/build_origin_review_index.py >/dev/null
  python3 tool/validate_origin_review_index.py >/dev/null
  python3 tool/build_editorial_locales.py >/dev/null
  # Reapply the reviewed 173-record six-locale snapshot after regeneration.
  # The app runtime, web, tests and release scripts must use the SAME pack.
  python3 tool/publish_ai_173_editorial.py >/dev/null
  python3 tool/validate_ai_173_publication.py >/dev/null
  python3 tool/publish_prepared_sixlocale_87.py >/dev/null
  python3 tool/publish_pr119_recovered_three.py >/dev/null
  python3 tool/validate_prepared_485_reachability.py >/dev/null
  python3 tool/publish_ai_183_translations.py >/dev/null
  python3 tool/validate_ai_183_translations.py >/dev/null
  python3 tool/publish_fasttrack_wave21_first5.py >/dev/null
  python3 tool/validate_fasttrack_wave21_first5.py >/dev/null
  python3 tool/fasttrack_parallel_604_contextual.py >/dev/null
  python3 tool/validate_fasttrack_parallel_604.py >/dev/null
  python3 tool/publish_source_grounded_origin_12.py >/dev/null
  python3 tool/validate_origin_enrichment_12.py >/dev/null
  python3 tool/curate_catalog_scope_153.py >/dev/null
  python3 tool/validate_catalog_scope_153.py >/dev/null
  python3 tool/curate_royal_personal_11.py >/dev/null
  python3 tool/apply_market_title_213_localizations.py >/dev/null
  python3 tool/apply_ph_ncca_title_43.py >/dev/null
  python3 tool/validate_royal11_and_title213.py >/dev/null
  python3 tool/apply_remaining_103_market_titles.py >/dev/null
  python3 tool/validate_remaining_103_titles.py >/dev/null
  python3 tool/apply_korean_50_and_de_title.py >/dev/null
  python3 tool/validate_final_titles_947.py >/dev/null
  python3 tool/build_content_pack.py >/dev/null
  
fi

if ! command -v flutter >/dev/null 2>&1; then
  echo "Flutter is required" >&2
  exit 1
fi

needs_create=0
[[ -f android/app/build.gradle.kts || -f android/app/build.gradle ]] || needs_create=1
[[ -f ios/Runner/Info.plist ]] || needs_create=1
[[ -f web/index.html ]] || needs_create=1

# Flutter platform scaffolding must never silently replace the committed
# dependency lock (observed with Flutter 3.47.3 and --no-pub).
lock_snapshot="$(mktemp)"
cp pubspec.lock "$lock_snapshot"
trap 'rm -f "$lock_snapshot"' EXIT

if [[ "$needs_create" -eq 1 ]]; then
  flutter create \
    --platforms=android,ios,web \
    --org com.riccardopinato \
    --project-name world_days \
    --no-pub \
    .
fi

# Restore source-controlled resolution before explicit flutter pub get.
if ! cmp -s pubspec.lock "$lock_snapshot"; then
  cp "$lock_snapshot" pubspec.lock
fi

# flutter create adds its default MyApp widget test; this project owns its tests.
rm -f test/widget_test.dart

python3 tool/configure_native_retention.py
python3 tool/configure_native_monetization.py
python3 tool/configure_native_content_pack.py
python3 tool/configure_android_signing.py

