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

## Checkpoint di apertura

- Storie create **in questa PR**: 0 (la PR rimane aperta come contenitore unico).
- Storie nuove **già integrate su main**: 313/428.
- Residuo prioritario da ri-verificare con ultimo artifact: 115.
- Nessun nuovo contenuto viene attribuito alla PR fino al commit reale dei sei testi sorgente.
