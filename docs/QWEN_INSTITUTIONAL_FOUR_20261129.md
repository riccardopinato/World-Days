# Qwen → fonte istituzionale → sei lingue → catalogo ufficiale (29 novembre 2026)

**Stato:** in PR #235, pubblicazione dell'app subordinata alla CI exact-head e al merge. Nessun deploy Web/Store attivato automaticamente.

## Quattro storie individuali revisionate
| Canonical ID | Data | Evento verificato | Evidenza primaria |
| --- | --- | --- | --- |
| `ba-dfat-national-day` | 25 novembre | Prima assemblea ZAVNOBiH del **1943**, ricorrenza della statualità bosniaca; non attribuire un unico regime di festività a tutte le giurisdizioni | Ministero della Sicurezza BiH; Ministero federale dell'istruzione |
| `ck-dfat-national-day` | 4 agosto | Costituzione/autogoverno delle Isole Cook dal **1965**, in libera associazione con la Nuova Zelanda | Ufficio del Primo Ministro delle Isole Cook |
| `ec-dfat-national-day` | **24 maggio** | Battaglia di Pichincha del **1822**, sotto Antonio José de Sucre; *non* la distinta data del 10 agosto | Ministero degli Esteri e Assemblea nazionale dell'Ecuador |
| `gw-dfat-national-day` | 24 settembre | Proclamazione dell'indipendenza della Guinea-Bissau nel **1973**; riconoscimento più ampio nel **1974** | Presidenza della Guinea-Bissau, United Nations Digital Library |

I link istituzionali puntuali e le affermazioni documentate si trovano in `data/editorial/waves/curated_428_wave02_sources/fasttrack_bulk_{id}.json`. Le narrazioni sono **24 testi originali AI-reviewed**, non le bozze Qwen anteriori che contenevano errori. `documentedIntroductionYear=null` per tutti: l'anno dell'evento storico non dimostra l'anno di istituzione legislativa della festività.

## Gate implementati
- SHA blob Git per ciascuna fonte; solo host istituzionali esplicitamente ammessi per ID.
- Riscontro data fissa/codice Paese/coorte contro il catalogo canonico.
- Fonti HTTPS specifiche, claim identificato, riferimento cronologico verificabile.
- Sei lingue non identiche all'inglese, lunghezza minima, anni storici coerenti e anti-fallback.
- Importazione nel catalogo solo tramite `tool/promote_curated_428_fasttrack_bulk_v1.py --publish`.
- Post-import: controllo byte per byte dei testi importati, fonte/provenienza, stato rich e parità degli ID.
- La coda di ricerca si riduce da **173 a 169** se e solo se tutte e quattro le storie superano il gate; i vecchi draft sono conservati come provenienza e contrassegnati come sostituiti.
- I workflow di rilascio Web Preview e Android QA/Production ricostruiscono esattamente lo stesso catalogo; rimangono a lancio manuale.

## Limiti
Una URL appartenente al governo non è da sola prova di tutti i fatti; i claim sono stati revisionati sulla documentazione dell'ente, senza inventare una certificazione umana professionale. `sourceReview=AI_PRIMARY_EVIDENCE_AND_SIX_LOCALE_CLAIM_REVIEW` significa dossier di fonti specifiche e revisione IA. Nessun contenuto è stato inviato al Play Store o distribuito agli utenti in questa operazione.

## Esecuzione di verifica
```bash
python3 tool/validate_qwen_institutional_four.py --source-only
# dopo tutte le precedenti fasi curate e il bulk importer:
python3 tool/promote_curated_428_fasttrack_bulk_v1.py --publish
python3 tool/validate_fasttrack_bulk_v1.py
python3 tool/validate_qwen_institutional_four.py --runtime
python3 tool/build_fasttrack_editorial_archive.py
```
