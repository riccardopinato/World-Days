# Recupero massivo World Days — Qwen + originali istituzionali (30/11/2026)

## Baseline verificata
Main `b28c8a2aa97a445f4f4682e6a8848e3ed9170f0e`:
- 947 ricorrenze canoniche nell'app; **259/428** già approfondite dopo i quattro import istituzionali della PR #235.
- **169** approfondimenti ancora da completare.
- **137** record nell'archivio secondario Qwen, 4 dei quali sono ora presenti nell'import istituzionale; **133** sono ancora da lavorare.
- **36** originali nella lingua dei rispettivi documenti (22 EN, 3 ES, 4 FR, 5 AR, 1 SR, 1 PT), con singoli riferimenti a fonti istituzionali, presenti nel pilot, **distinti** dai 137 record secondari; traduzioni in corso: non riprodurre le lingue già completate e conservare l'originale.
- Il ledger Qwen delle traduzioni è una terza dimensione: non sommare i 109 ID QA ai 137 record bozza.

## Recupero approvato
1. Censimento deterministico e **read-only** dei 169 ID attivi e 173 record storici, con prove SHA-256 e un'azione per ID.
2. Una sola corsia per **tutti i 36 originali già ricercati**, senza rigenerare le storie: 6 corsie parallele EN/IT/ES/FR/DE/PT (cinque traduzioni per originale e preservazione della lingua nativa) con modello locale open weight Qwen 2.5 3B, cache e retry selettivi.
3. Il ledger permanente `automation/world-days-primary-originals-recovery:data/editorial/reviews/fasttrack_qwen_primary_originals_recovery.json` conserva la provenienza istituzionale e tutte le lingue per ID; i file candidati all'import sono generati come dati di revisione in `data/editorial/reviews/qwen_primary_originals_export/`, **senza pubblicazione diretta**.
4. I testi vengono inviati in HOLD se URL non attendibile, data canonica incongruente, anni non supportati dai claim istituzionali, lingue mancanti o traduzioni incoerenti. Gli esiti parziali restano salvati, non si rigenerano i testi già validi.
5. Il flusso Qwen secondario da 133 ID rimane autonomo; il nuovo recupero non sostituisce o sovrascrive i 137 record e non altera il catalogo pubblicato.
6. La produzione editoriale è pronta a un'unica PR di import dei soli dossier che supereranno un successivo controllo diretto delle fonti e il QA semantico; non sono necessarie certificazioni professionali esterne per i normali contenuti culturali.

## Operatività
- Trigger su CI `main` verde, manuale e reconciliation ogni 3 ore. Ogni esecuzione legge la coda esatta dall'artifact della CI e riconcilia gli ID già completati.
- Lotto preferito `36` (il totale residuo), sei corsie contemporanee (non è necessaria inferenza per la lingua originale), nessuna micro-PR per ogni storia.
- Report `world-days-169-qwen-recovery-inventory` creato **prima** di installare Qwen, così il lavoro viene misurato anche quando il modello non parte.
- PR di revisione Qwen aperta come **Draft e HOLD**. Una PR separata per importare il materiale corretto nel catalogo dovrà essere green sull'esatto head SHA e integrata secondo le regole App Factory.
- `runtimePublished`, `humanCertified`, `primarySourceVerified` sono sempre falsi per le sole traduzioni automatiche. Una citazione istituzionale preesistente non certifica ogni frase senza confronto diretto.

## Comandi
```bash
python3 -m unittest discover -s tests -p test_fasttrack_qwen_recover_originals.py -v
python3 -m unittest discover -s tests -p test_fasttrack_qwen_recovery_inventory.py -v
python3 tool/fasttrack_qwen_recover_originals.py prepare --queue build/primary_recovery/queue.json --limit 36 --out build/primary_recovery/gate.json
```
