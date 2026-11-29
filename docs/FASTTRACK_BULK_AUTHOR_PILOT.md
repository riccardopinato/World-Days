# World Days — bulk-author / translate / import pilot (173 remaining)

**Experimental workflow only. This does not change central App Factory Core or
the default Fast Track IA rules.**

The 428 canonical IDs include 255 records already rich at the last verified
runtime baseline. The 281-ID queue from 2026-11-27 is **not** the live backlog:
it contains items subsequently published by previous waves. The only safe way
to derive the remaining 173 is from actual six-locale runtime editorial
statuses AFTER the cumulative importer has run.

## Single archive pilot

1. Build the runtime app content with existing Development checks.
2. Run `python3 tool/build_fasttrack_editorial_archive.py`. The output is
   `build/fasttrack_archive_173/editorial_work_archive.json`.
3. Research and write each source-grounded **original** in the archive, leaving
   dubious dates and disputed historical claims on HOLD; do not make up
   institutional sources or pretend the script called an LLM.
4. Translate the complete originals into EN/IT/ES/FR/DE/PT. Validate
   six-locale historical year parity, actual native phrasing, sources,
   recurrence, canonical ID, and plagiarism/rights.
5. The established source-pinned cumulative manifest importer remains the only
   runtime publication mechanism; use per-ID HOLD so incomplete entries cannot
   block complete entries.

Use `--previous /path/to/previous/editorial_work_archive.json` when refreshing
the archive to keep source drafts and translations. If an ID was published,
the tool fails instead of silently deleting user-authored text: reconcile it
deliberately before continuing. Archive contents are draft data, not runtime
assets or claimed completed stories.

## Pilot acceptance metrics

* Exact pending ID count, zero duplicates, parity across all six runtime
  locales and zero overlap with already-published manifest IDs.
* Single consolidated output instead of per-story PR churn.
* No history lost on repeated generation.
* Record original text count, six-locale-complete count, domain QA pass/holds,
  total workflow duration, and number of merge/CI iterations.
* Promote this as a generic Fast Track pattern **only after** producing genuine
  content and demonstrating time/quality improvements against the old process.

No fresh stories, translations, or publication are performed by the initial
archive builder. The experiment is not complete until content production and
the import validation are measured.

## Incremental original-writing pilot — 29 November 2026

A single source-researched English-original corpus now lives at
`data/editorial/reviews/fasttrack_bulk_originals_pilot_20261129.json`.
It deliberately contains **zero translated texts** and does not publish to the
runtime catalog. Its country/date/source records are treated as immutable
research input, checked against the post-import 173-ID queue. Each item must
have an original of at least 165 characters and an HTTPS institutional source;
an already-rich ID fails rather than being silently re-authored.

Re-run `python3 tool/build_fasttrack_editorial_archive.py` during Development
checks to overlay all valid research originals into the **same 173-record
archive**. Follow-on original-writing batches append records to this one
corpus; only after the remaining originals are complete should the translation
stage populate the six locale keys. Provenance is research-backed, not an
independent human certificate. CI validates count/parity but never substitutes
for historical editorial review.

## Native-language source-first rule

For each remaining country/observance, begin with **the language of the actual
institutional document used**, not English by default and not a guess based on
the country's official language. Store `originalLocale`, `originalKind` and
the `documentLocale` + `sourceRelation` of each evidence item. A directly
consulted French institutional document may yield a French editorial
original; an English United Nations page about a French-speaking country is
English-language evidence, not proof of a French-language original.

A retrieved factual reference does not mean the story itself was written or
certified by that institution. `ORIGINAL_EDITORIAL_SYNTHESIS` explicitly
marks independently authored synthesis; cite institutional claims but do not
copy entire pages or suggest institutional endorsement. For multilingual
institutions select the genuinely consulted page language. For countries with
multiple official languages, use the most directly relevant authoritative
document language rather than arbitrary national-language rules.

The source original can use a locale outside the six release locales
(e.g. `ar`, `zh`, `ko`). When translation begins, the original is reused
unchanged for its matching release locale if one exists; the remaining release
locales receive new translations EN/IT/ES/FR/DE/PT. For originals outside
the six target locales all six translations must be authored and reviewed.
Keep `translations` empty until actual translations exist. Strict per-ID
date/year/title/source QA and publication into **World Days**, not WordPress,
are separate final stages.

The ten existing drafts currently use English documents from institutional
sources; this records their *actual source* language and does not claim English
is native to all ten countries. Replace or complement a draft with a local
institutional-language source only following a traceable source review;
source-language changes must not silently overwrite editorial prose.
