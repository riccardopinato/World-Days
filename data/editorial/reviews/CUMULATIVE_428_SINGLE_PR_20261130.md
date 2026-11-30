# World Days — unica PR cumulativa per completare 428 originali

## Decisione prodotto / processo, 30 novembre 2026

**Una sola PR editoriale di produzione fino al completamento**, senza PR per micro-lotti. Ogni sessione aggiunge nuove storie direttamente sullo stesso ramo e aggiorna in-place il manifesto cumulativo `data/editorial/reviews/fasttrack_bulk_manifest_v1.json`. Non creare ulteriori PR per lo stesso backlog. Questa PR è la destinazione esclusiva dei nuovi originali del cohort 428.

- Base confermata: `World-Days/main@55a12a4210bbb80a07f6632cfef8d8552c2973a2` (merge #254), pack `2026.11.30.13`.
- Stato iniziale verificato nel job di import della PR #254: **313 / 428** storie di origine specifica, **115** contestuali residue; 947 giornate canoniche, EN/IT/ES/FR/DE/PT. L'archivio post-import CI prevale sempre su questi numeri storici.
- Recuperare dall'ultimo artifact CI `world-days-fasttrack-173-editorial-work-archive` gli ID che risultano **ancora contestuali nel runtime**. Intersecare con la coda autorizzata dei tre blocchi e deduplicare il manifesto già integrato. ID esterni alla coda o già ricchi restano in HOLD/ricerca, senza forzature.
- Lavorare per lotti **20–100 ID distinti**, quando le fonti primarie e le risorse lo consentono. Ogni lotto aggiunge i suoi JSON di origine, sei narrazioni, revisione IA proporzionata e SHA Git dei sorgenti al manifesto **sullo stesso ramo e nella stessa PR**.
- Verificare date, nomi, anni, natura della ricorrenza, fonti primarie, sei lingue, QA e deduplica. Non inventare fonti, né ammettere anniversari di nascita/morte; distinguere data dell'evento dall'anno di istituzione della ricorrenza.
- Eseguire preflight rapido per ogni lotto quando disponibile; una CI completa al termine di un lotto consistente o prima del merge, non una PR o un merge per singola storia.
- **Non eseguire il merge di questa PR mentre rimangono ID eleggibili da produrre**, salvo blocco materiale documentato o istruzione esplicita dell'utente. A fine produzione, richiedere PASS exact-head: preflight, Development checks, report importer (`hold=0` sugli ID integrabili), review e stato mergeable clean. Nessuna pubblicazione automatica APK o Play.
- Aggiornare in questo file solo checkpoint comprovati da GitHub; non confondere testi scritti, testi in revisione e contenuti già effettivamente pubblicati su `main`.

## Checkpoint verificato della PR cumulativa — 30 novembre 2026

- PR #255 aperta, in bozza, branch `editorial/curated428-single-cumulative-to-completion`, head `2a95b30e20e9c090ec164ee38dd04838002c5823` prima di questo aggiornamento documentale.
- Storie **già integrate su main** alla baseline verificata: **313/428**; **115** contestuali al momento della baseline, non ricalcolati da un artifact post-import successivo.
- **8 nuovi originali istituzionali in questa PR**, con 6 localizzazioni ciascuno (48 testi), ancora **non integrati su main**. Gli ID sono registrati nel manifest con `sourcePR=255` e SHA dei blob.
- Ultimi gate documentati per il precedente head editoriale: Fast Track preflight run `46394475348` SUCCESS; Development checks run `46394475352` SUCCESS; importer preview `candidates=99 integrated=99 hold=0 total=321`. Questi risultati **non certificano** il nuovo head prodotto da questa modifica documentale.
- Residuo condizionale dopo eventuale merge degli otto: **107/428**, soggetto a nuova deduplicazione runtime. I 32 ID fuori allowlist restano in ricerca/HOLD e non sono importabili forzando la source queue.
- Prossimo lavoro: scaricare artifact SUCCESS più recente, incrociare `QUEUED_FOR_RESEARCH` con cohort e source queue immutabile, quindi aggiungere nuovi originali e traduzioni sul medesimo branch. Nessun merge intermedio.


## Riconciliazione cumulativa — 30 novembre 2026, 11:57 Europe/Rome

- La PR #255 risulta ancora la destinazione unica. Il manifesto del ramo dichiara `contentPackVersion=2026.11.30.19` e 119 record cumulativi; rispetto ai 91 del baseline sono 28 sorgenti editoriali aggiuntive, ciascuna con sei narrazioni (168 testi), **non pubblicate su main**.
- Main baseline dell'ultimo import verificato: 313/428; preview condizionale del ramo: 341/428, residuo 87, **non dichiarare integrato** prima di Development checks SUCCESS exact-head e verifica `hold=0` nel report importer.
- Per `bbfe6ac55d275d9b4740d8b77d168aa8f2f88ad6`, Fast Track preflight #46404736133 SUCCESS; Development checks #46404736361 ancora `in_progress` all'ultima interrogazione. Nessun merge intermedio autorizzato.
- Prossimo batch: ottenere archivio post-import SUCCESS recente, incrociare pending ID con allowlist immutabile e 28 ID già presenti nel ramo; usare esclusivamente la PR #255, senza duplicazioni o promozioni di ricerca fuori coda.
