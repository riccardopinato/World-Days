# Fast Track IA 2.0 — seconda fase Qwen (29 novembre 2026)

## Perimetro e stato
Motore in PR. Le prove finali dipendono da CI exact-head e da un workflow reale successivo al merge. Non dichiarare complete traduzioni non ancora materializzate.

- Fonte: `automation/world-days-ai-candidates:data/editorial/reviews/fasttrack_v2_ai_candidates.json`.
- Trigger: completamento del workflow Qwen bozze, push di bootstrap, pianificazione di recupero e avvio manuale.
- Primo passaggio: verifica automatica di titoli, pertinenza delle *pagine sorgente* rispetto alla ricorrenza, anni presenti nei passaggi pertinenti, testo minimo, id/fingerprint e deduplica.
- Cinque runner paralleli, uno per lingua IT/ES/FR/DE/PT; EN originale conservato e legato allo SHA della candidata.
- QA di stringhe non vuote, lingua plausibile, anni allineati, assenza di testo metalinguistico e SHA della fonte esatto.
- Registro persistente: `automation/world-days-ai-editorial-hold:data/editorial/reviews/fasttrack_v2_editorial_pipeline.json`; PR di lavoro in bozza.
- Elaborazione incrementale e idempotente: stesso ID e stesso fingerprint non sono tradotti nuovamente; cambiare la bozza invalida le precedenti traduzioni.
- Lotto di collaudo push da 5, default da 12; ricomincia per lotti successivi con continuità e controllo di concorrenza. Ogni lingua può scrivere checkpoint indipendenti in artifact Actions.

## Sicurezza dei contenuti
Wikipedia e altre fonti secondarie di scoperta NON dimostrano verifiche istituzionali. Anche un record `QA_TRANSLATIONS_COMPLETE_HOLD_PRIMARY_SOURCES` **non è pubblicabile**: attesta soltanto la presenza di sei testi che superano controlli automatici parziali. I record con fonti fuori tema, ad esempio un articolo navale usato per una ricorrenza commemorativa, vengono isolati prima della traduzione.

Senza fonte primaria appropriata, ricostruzione delle date/fatti e QA storico-fattuale proporzionato, `primarySourceVerified`, `humanCertified` e `runtimePublished` restano falsi. Nessun sistema di pubblicazione automatica delle 947 schede o di generazione di un nuovo catalogo è incluso in questa fase. Una promozione successiva richiede importatore deterministico, gate editoriali e CI indipendenti.

## Recupero
1. Le bozze Qwen restano nel loro branch.
2. Una corsia di traduzione fallita non modifica la pubblicazione; il batch non viene finalizzato se un job critico fallisce.
3. Il trigger orario di recupero e il confronto ID/fingerprint riprendono il lavoro.
4. Una PR separata preserva QA e bozze senza conflitti con la generazione.
5. Le lingue che non passano il controllo restano in HOLD con motivo, mentre il resto del lotto prosegue.

## Prove richieste
- Test automatici: `python3 -m unittest discover -s tests -p test_fasttrack_qwen_editorial_v2.py -v`.
- Development checks exact-head PASS prima del merge.
- Workflow reale PASS con prova di lavoro su almeno una candidata e sei lingue, non simulazioni.
- Contatori finali separati: `processed`, `eligible`, `HOLD`, `QA_TRANSLATIONS_COMPLETE_HOLD_PRIMARY_SOURCES`, `runtimePublished=0`.

## Recupero linguistico mirato — integrazione successiva
- Se un output è una copia inglese, cambia gli anni o non passa altri controlli, la stessa corsia Qwen riprova al massimo tre volte con una richiesta correttiva esplicita.
- Se il lotto termina comunque in `HOLD_TRANSLATION_QA`, il successivo ciclo può rivalutare il medesimo fingerprint per non più di due round complessivi.
- Le lingue già approvate strutturalmente vengono recuperate dal registro precedente senza riscaricare il modello né rigenerare il testo; soltanto le lingue ancora in HOLD consumano inferenza.
- Le verifiche continuano a rimanere strutturali: nessun output diventa pubblicabile senza fonti primarie e revisione storico-fattuale proporzionata.
