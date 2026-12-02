# World Days — gold-standard historical stories, wave 1

**User reference:** International Day of Sport for Development and Peace, five
screenshots. Product-wide UI contract is already implemented on main via
[PR #273](https://github.com/riccardopinato/World-Days/pull/273). This follow-up
changes researched **content availability**; it does not reimplement the UI.

## Evidence at baseline, from Development checks #46663750295

- Public layout: **1001/1001**. Six-locale individually complete historical
  profiles: **0/1001** before this PR.
- Source-specific historical founder in EN/IT: **325** each, versus zero in
  ES/FR/DE/PT because a conservative gate only allowed EN/IT.
- Investigation found **five** already source-linked, complete in all six
  languages, yet previously falling back to English despite stored copy.
  Identity/source Git blobs are pinned in
  `data/editorial/admissions/gold_story_source_sixlocale_wave01_20261201.json`:
  World Braille Day, International Day of Education, World Environment Day,
  St Brigid's Day (Irish holiday) and World Oceans Day.
- These five are now the **only** additional 4-locale source-history previews.
  This is source-linked AI editorial copy, **not** independent native-language
  or human historical certification. No new historical facts were generated.
  The original source-batch files and the screenshots remain untouched.

## Fast Track completion path for the rest

1. Rebuild source research ledger and enforce exact source Git blobs before
   allowing translated fields in the Flutter historical card.
2. Run `tool/report_story_template_coverage.py` to remeasure genuine
   all-six deep completeness and record absent fields, not just layout.
3. Run `tool/export_gold_story_translation_wave.py`, yielding **100 real
   bilingual source histories** with immutable EN/IT fields, originators,
   citations, introduced year, and **400 ES/FR/DE/PT translation tasks**.
   The export is a deterministic ready-to-translate work queue, *not*
   completed translations or a background AI job.
4. Only after source-specific QA, year/date/authority parity, coherence and
   locale checks should a new immutable translation dossier receive a
   separately reviewed admission manifest. Source drift/failed checks HOLD.
5. The remaining origin-unresearched days form a **separate** research lane
   (no founding authority invented from current sponsoring institution).
6. Preserve 1005 canonical / 1001 visible, all 424 legacy source-rich stories,
   source tiers, date semantics, user favorites and localizations.

CI/Flutter/Web tests and physical Android review are independent gates.
No Store or Web deploy is triggered by this documentation.
