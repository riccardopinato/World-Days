# World Days — Fast Track IA 2.0: cumulative importer, scoped HOLD and moving dates

Factory baseline: `571f864d0fa21c71dce1c925c304900ee2e1e6c2`.

The existing bulk manifest is the single admission list: no new per-batch Python
importers, no automatic promotion from raw source-file presence, no human
professional signature required for normal delegated AI editorial review.

Incremental content authoring:
1. Prepare disjoint sets of up to 100 canonical IDs per lane (up to 4
   *actual working* lanes when source production capacity permits).
2. Produce all six locale narratives and source evidence in one source dossier.
3. Append the source path and Git blob SHA to the cumulative manifest *once per
   ready ID*. Do not overwrite another lane's writes; consolidate at commit/PR.
4. `--preflight`: verify each source separately. Damaged/missing files remain
   HOLD_SOURCE_INTEGRITY, not an all-record exception.
5. `--publish`: re-materialize from the stable baseline and import accepted
   IDs in all six languages; preserve individual HOLD and existing rich entries.
6. Required editorial Python checks run on the exact PR head; Flutter release
   checks remain necessary on code changes/explicit release, not every text.

Calendar: supports exact fixed day; FIRST/SECOND/THIRD/FOURTH/FIFTH weekday
of month; last weekday; first weekday on/after a calendar day. A moving source
code must match the canonical recurrence *exactly*. No fixed occurrence is
inferred from a movable holiday. All unknown or ambiguous recurrence rules
remain HOLD and demand source review.

Safety: unknown/out-of-catalog IDs, cross-locale year conflicts, fallback text,
weak evidence, mismatched source SHA, and existing rich content remain untouched.
Offline checks do not certify historical accuracy; no paid AI or proprietary
image pipeline is invoked.

The importer still reconstructs immutable historical source waves for the
runtime pack. Once a full differential pack equivalence test exists, the legacy
41 wave validators can be retired safely; they are not removed in this PR.

## 1 dicembre 2026 — Fast Track IA 3.0, ricerca istituzionale scalabile

La fase di coordinamento `tool/fasttrack_institutional_batch_runner.py` accetta ora **fino a 100 file di ricerca indipendenti × 50 candidati ciascuno** (capacita' di scheduling 5.000) e **1–8 worker**. Il limite **50 per file** del donor istituzionale non viene alterato e non esiste alcuna promozione automatica a catalogo: solo `RESEARCH_REVIEWABLE` / `BLOCKED`, senza certificare siti o date.

Test di regressione: limite 100 file, rigetto di 101, 8 thread, deduplica cross-batch, blocco di ID/alias conflittuali e conservazione della modalita' read-only. Queste prove sono test di coordinamento, NON 5.000 dossier reali generati, NOT published, e non dimostrano speedup per carichi CPU.

Il sottoinsieme 428 storico gia' riconciliato sul runtime del 30 novembre (424/424 ammissibili, 4 esclusi) non e' una coda nuova. I cinque dossier WHO/UNESCO del 1 dicembre restano ricerca: necessaria ammissione canonica e verifica di dominio prima di qualunque modifica al dataset app.
