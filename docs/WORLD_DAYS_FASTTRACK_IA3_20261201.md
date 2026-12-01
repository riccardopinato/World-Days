# World Days — Fast Track IA 3.0, 1 December 2026

**Baseline:** `main@6ab6da3af98261166717fb692e4521c939e98f95` (PR #264 included). This change creates **source-only** research, no publication. The 424/424 historical eligible originals stay unchanged; 947 generated / 943 user-visible stay unchanged pending admission.

## New primary UNESCO leads

| Title | Date | Evidence | Classification |
| --- | --- | --- | --- |
| World Greek Language Day | 9 February | UNESCO 43rd General Conference agenda 4.16 (43 C/38); UNESCO event 9 Feb 2026 | UNESCO-proclaimed, 2025 |
| International Taijiquan Day | 21 March | UNESCO 43rd Conference approval; UNESCO science-day list and inaugural celebration 2026 | UNESCO-proclaimed, 2025 |

Two distinct original English narratives and translations IT/ES/FR/DE/PT (**12 source-only drafts**) live at `data/intake/fasttrack_ia3_unesco_new_two_20261201.json`. Both require complete generated-runtime semantic/alias admission checking before app inclusion. **Note:** UNESCO's Paris event on **18 March 2026** is not the recurring International Taijiquan Day (21 March); likewise events for Greek Language Day do not shift 9 February.

Primary:
- https://www.unesco.org/en/general-conference/43/commissions/apx
- https://www.unesco.org/en/event/world-greek-language-day-0?hub=68184
- https://www.unesco.org/en/articles/celebration-international-taijiquan-day-fit-life-go-taiji?hub=365
- https://www.unesco.org/en/sciences/days

**Already canonical, NOT new:** UNESCO International Day **for** Small Island Developing States (25 April), and International Day **for** Caves and Karst (13 September). These are present in `tool/build_dataset.py` and must not be reimported under synonymous **of** variants.

## Broad research inventory, no fake 58 publications

The 516-entry mixed Tier-B/C discovery archive provides **58 unique research targets** (not 58 valid world days), with old date hints not independently checked. Two targets use institutional Tier-B calendar cross-checks, which are not evidence of originator recognition; other source rows are Tier C. The `tool/fasttrack_ia3_source58.py` script screens them against the generated catalog's English and Italian labels and aliases, failing closed. Reports retain explicit HOLD status for every ID; exact title collision count emerges from the generated build, not from stale roadmap estimates.

A real new admission needs a primary originator source, verified identity/aliases, correct recurrence for 2026–2028, authority classification, six localized editorial drafts passing QA, and tests for runtime catalog, calendars, saved state and unchanged exclusions. The current Fast Track 3.0 orchestrator's **100×50/8-worker** throughput is *scheduling capacity*; these 58 discovery records are *not* certified and no parallel worker executions are claimed in this PR. No APK or Play release implied.

The five WHO/UNESCO dossiers from #263 remain source-only and have not been double-counted. Critical global-vs-local distinction: WHO World Leprosy Day is the last Sunday of January globally; 30 January is observed in India, not the global rule.

**Visible catalog goal:** 1,001+ requires 58 actual new, separately admitted identities. The count remains **943** after this research PR.
