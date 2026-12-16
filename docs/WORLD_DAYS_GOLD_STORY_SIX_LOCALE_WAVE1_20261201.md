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

## Ciclo 01 — wave 02–04: fascicolo di preparazione, nessuna ammissione

La [Draft #278](https://github.com/riccardopinato/World-Days/pull/278) conserva
220 testimoni e i relativi esiti storici Qwen. I 101 dossier residui aggiungono
un `editorialResidualReview` nei ledger HOLD esistenti; le rettifiche ai dossier
della fase precedente aggiungono solo un `editorialCloseout`. Le impronte di
sorgente, donor (quando usato), Qwen e candidato sono verificate separatamente.
Nel [report QA](../reports/gold_history_future_02_04_qa.json),
`editorialReadiness` distingue le candidature e gli HOLD dai contatori
storici di traduzione. Una candidatura non è un'ammissione o un'autorizzazione
di pubblicazione. L'anniversario fuori coorte resta escluso.

- Prima di ogni decisione sulla #278, verificare la
  [Draft #275](https://github.com/riccardopinato/World-Days/pull/275) sugli head
  effettivi. La base della chiusura è `bcb76a7`: rilettura della wave01 contro
  i 100 testimoni originali, **279/400** coppie QA provvisorie, **28** ID completi,
  **121** coppie residue (incluse otto escluse permanentemente, per due
  anniversari). Questi esiti sono distinti dai contatori delle wave 02–04.
- Se il proprietario autorizza separatamente l'integrazione sorgente, chiudere
  prima la decisione relativa alla #275. Verificare nuovamente il nuovo stack
  con `main`, regole, esiti sullo SHA effettivo e protezione degli originali.
  Il checkout sintetico GitHub non è un merge effettuato.
- Per un'eventuale ammissione successiva, usare il manifesto separato previsto
  dal contratto: ID esatti, file e blob, fonte/candidato/manifesto con
  impronta, rilettura delle fonti e delle sei lingue, assenza di collisioni
  d'identità, diritti e ricorrenza confermati. Le proposte alternative
  `sourcePatch` e `calendarProposal` restano fuori; non si risolve una
  discordanza cambiando solo l'etichetta HOLD.
- Prima della relativa decisione di runtime verificare importatore esistente,
  equivalenza senza rete, invarianti del catalogo, CI sul commit finale e
  gate di rilascio/QA. `OWNER_RELEASE_HOLD` rimane indipendente e non mutato.
  Nessuna certificazione umana aggiunta. Non riscrivere il calendario,
  i bundle pubblicati o gli output Qwen per questo passaggio.

## Ciclo 02 — Preflight di ammissione separato dal runtime

La #275 rimane Draft; la base per il preflight della #278 è
`d4482965b745db8af910eff7ce5165af5b1d4317`. Wave01, ricalcolata contro
l'artefatto sorgente immutato: **387/400** coppie QA di lingua e struttura,
**95** dossier completi, **13** celle non pronte (8 esclusioni per due
anniversari e 5 HOLD). Non confondere 95 dossier completi con 95 approvazioni.

Le wave 02–04 conservano **139 candidabili ai controlli successivi, 80 HOLD
e un anniversario escluso**. Per gli 80, `editorialHoldReassessment` lega
la conclusione e il blocco residuo alla versione del dossier già verificata. Le
prove parziali riaperte e i riferimenti riutilizzati non sostituiscono la fonte
congelata, non attivano proposte al calendario e non promuovono il record.

`tool/gold_history_admission_preflight.py` verifica identità, ricorrenza,
testimone EN/IT, dossier in sei lingue, assenza di collisioni e esclusioni.
Produce **un manifesto staging vuoto** e un report tecnico distinto; non
offre comandi di importazione o pubblicazione. Nel collaudo isolato, il loader
esistente ha letto 139 candidati in lotti da cinque; il builder vero ha prodotto
un indice di prova con 1.111 ID, cinque anteprime di prova e zero approvazioni
rich editorial. Questi risultati non attestano una nuova verifica di tutte le
fonti, il riuso legale delle opere o una decisione sulla Draft #275.

Prima dell'ammissione reale, chiudere la dipendenza #275, verificare gli head
effettivi e decidere per ID le prove di fonte e i diritti. Nessun aggiornamento
al manifesto delle cinque anteprime correnti o a `OWNER_RELEASE_HOLD`.
