# World Days — Roadmap 10 step, registro esecuzione (01/12/2026)

Scope: `riccardopinato/World-Days`, solo Chat, nessun servizio a pagamento,
nessun rilascio Play/Android senza exact-artifact, controlli provider e prove
fisiche. Master corrente risolto da `App-Factory-Core@71dbfc8240643fa888536e238b71980f1bb3337a`.

## Baseline verificata (NON il precedente 301/428 del README storico)

- `main@5a023babb04380ea6413854a26983fefb3d67388`;
  Development checks [#46531697039](https://github.com/riccardopinato/World-Days/actions/runs/46531697039) **SUCCESS**;
  Qwen recovery read-only [#46532197031](https://github.com/riccardopinato/World-Days/actions/runs/46532197031) **SUCCESS**.
- Sorgente censita: **1111 ID**, di cui **164** esclusi dall'originaria selezione editoriale,
  per una base generata di **947 ID**.
- Coorte storica: **428 ID**. Dal runtime `FASTTRACK_BULK_IN_SCOPE_RESULT`:
  **424/424 ID in-scope** con origine specifica; **4/428** già esclusi dalla visibilità
  dal ledger `curated428_final_scope_decisions_20261130.json`.
  La base resta 947 record, con **943** effettivamente visibili dopo le quattro
  esclusioni. Non fare finta che i quattro siano traduzioni mancanti.
- Post-import `FASTTRACK_BULK_INTEGRATION_RESULT` su `main`:
  **202 importati in quel passaggio, 0 HOLD, cumulativo 424**,
  content pack `2026.11.30.62`. I 202 non sono ulteriori ai 424.
- Qwen `AUTHORITATIVE_PENDING 4` e
  `QWEN_CANONICAL_BULK_INVENTORY` segnano tutti e quattro
  `EXCLUDED_FROM_VISIBLE_CATALOG_NO_EDITORIAL_WORK`.
  I 36 originali pilot sono `SUPERSEDED_BY_APP_CATALOG_OR_NOT_PENDING`,
  non una nuova coda di traduzioni.
- Queste prove sono CI e content-pack, **non** collaudo Android/Play,
  verifica umana professionale o certificazione indipendente dei fatti.

## Roadmap e criteri di chiusura

| # | Intervento | Stato di questa tranche | Gate di chiusura |
| - | - | - | - |
| 1 | Censimento e riconciliazione | Implementazione del reporter read-only e test | CI exact-head con ricevuta runtime; README/ROADMAP aggiornati |
| 2 | Pulizia PR storiche | Triage dei rami HOLD e PR obsolete | Chiudere solo le proposte dimostrabilmente superate; preservare ricerca non promossa |
| 3 | Fast Track IA Massivo | Multi-batch bounded (20 file × 50 candidati), 1–4 thread, collisioni cross-batch | Synthetic tests, CI e report senza side effect |
| 4 | Recupero sette WHO/UNESCO | Report di corrispondenza canonica e ricorrenze 2026–2028 | Nessun nuovo ID automatico da fonte già archiviata; verifica individuale |
| 5 | Crescita verso 1.000+ | **NON COMPLETATA** | Almeno 53 nuovi ID realmente distinti, fonti/ricorrenze/6 lingue e approvazione del relativo gate |
| 6 | Schede storiche nuove | **NON COMPLETATA** per nuovi ID | Originali e cinque localizzazioni per ogni ID ammesso, QA per dato |
| 7 | QA linguistica e storica | Esistenti validatori + nuovi controlli dedup/coverage | HOLD per record, report allineato al catalogo dopo import |
| 8 | UI Today/Discover/Calendar/World | Primo polish estetico in questa tranche; **non il redesign completo** | flutter analyze/test/Web visual/accettazione design |
| 9 | Retention | Salvataggio diretto del giorno principale; altri cicli da validare | Tap/favorite e regressione Saved, notifiche/device separati |
| 10 | QA, APK, Store | Preflight di codebase e check di release nel pipeline CI | APK/AAB firmati, hash, Play Billing, device e consenso; nessuna pubblicazione implicita |

### PR storiche da non integrare acriticamente

| PR | Situazione e azione appropriata |
| - | - |
| #238 | 36 originali; Qwen recovery attuale dice tutti i 36 superati/non pending. Non contare come 36 aggiunte |
| #233/#231 | Bozze Qwen in HOLD: tenerle come archivi ricerca; non fare merge contenuti |
| #226 | Il pilot di ramo contiene 37 originali contro 36 di main; il record Ghana aggiuntivo e la versione alternativa Barbados NON sono copie identiche. Conservare come ricerca e non fare merge o chiudere per semplice deduzione da Qwen |
| #160/#156 | Coorti originarie elaborate a valle: niente reimport senza confronto ID e blob |
| #120/#119 | PH/KR/CA: la vecchia 173 non è la coda attiva; quattro residui esclusi; non duplicare 6-locale |
| #75/#73 | Proposte istituzionali precedenti su baseline obsoleta; utilizzare SOLO fonti archiviate, no old schema |
| #74 | Donor 0–50 salvato in PR #261; pipeline auto-publish legacy NON importata |
| #70/#69/#68/#67/#64 | Staging discovery/storia: solo ricerca, verifica per ID prima di qualsiasi ammissione |
| #8 | Retention/native storica: confronto con i gate fisici correnti prima di eventuale merge |

### Research seven istituzionale: stato e non-goals

PR #260 ha copiato senza mutazioni le cinque fonti WHO e le due UNESCO
nei file `data/research/*SOURCE_AUDIT_20261110.json`; ora
`tool/reconcile_seven_institutional_sources.py` confronta nomi/alias con
il catalogo GENERATO corrente e ricalcola date 2026/2027/2028.
La ricerca web WHO/UNESCO del 01/12/2026 ha confermato:
WHO hearing 3 marzo; hand hygiene 5 maggio; rabies 28 settembre;
polio 24 ottobre; leprosy ultima domenica di gennaio;
UNESCO women in multilateralism 25 gennaio (41 C/57, 2021);
school bullying prima giornata di giovedì di novembre.
**Queste fonti non provano che il record sia assente dal catalogo**:
confrontare gli esiti prima di proporre ammissioni.

### Architettura batch

`tool/fasttrack_institutional_batch_runner.py` importa il donor già presente
in `tool/fasttrack_institutional_intake.py`, riutilizzando le sue regole;
ammette 1–20 batch, massimo 50 candidati per file; max quattro worker limitati.
I report sono ordinati deterministicamente, con HOLD individuale e dei file
invalidi; collisioni di ID/nome/alias tra batch non passano.
`publicationAuthorized=false`, `humanCertified=false`,
`runtimeChanged=false`, `sourceClaimsIndependentlyVerified=false` rimangono
invarianti. La concorrenza è limitata e non garantisce speedup per carichi CPU.
La CI prova il template vuoto e riporta tutte le unità nell'artefatto.

Esempio (dopo la generazione del catalogo, solo locale):

```bash
python3 tool/fasttrack_institutional_batch_runner.py \
  --inputs data/intake/cohort_a.json data/intake/cohort_b.json \
  --report build/research_batches.json --workers 4
```

## Gap non aggirabili

La roadmap non può considerare **53 giorni nuovi** verificati sulla base del solo
numero 947 o delle sette fonti già archiviate; occorrono 53 identità nuove e
ricorrenze/fonti per ciascuna. Le traduzioni IA non sostituiscono la verifica
dell'istituzione e della data. Il rilascio richiede prove su dispositivo reale,
bilancio UMP/AdMob, sandbox Play e firme di APK/AAB sul medesimo SHA. La CI
verde non consente di chiamare `Store Ready` il software.

### Uscita dalla tranche

Fissare PR e head, run di CI exact-head, import runtime `424/424` eleggibili,
report source-only delle sette fonti, numero reale di nuovi ID (`0` se nessuno),
e QA Flutter/Web. Senza prove complete, segnalare `PARTIAL` senza simulare
attività già svolte o lavori asincroni.
