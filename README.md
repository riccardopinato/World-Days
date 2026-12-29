## 1 dicembre 2026 — Standard storico Gold, nuove traduzioni da fonti esistenti

Dopo la struttura già uniforme della PR #273, questa tranche sblocca **cinque ricostruzioni storiche complete EN/IT/ES/FR/DE/PT** che esistevano nei dossier primari ma non erano ammesse dalla UI. Le fonti originali sono vincolate ai blob Git. Una pipeline incrementale prepara inoltre **100 origini IT/EN già documentate e 400 attività di traduzione** in quattro lingue, senza eseguirle né pubblicarle automaticamente. La quota storica completa nelle sei lingue è misurata dalla CI e non va confusa con 1.001 layout uniformi. [Dossier operativo](docs/WORLD_DAYS_GOLD_STORY_SIX_LOCALE_WAVE1_20261201.md).

## 1 December 2026 — approved universal gold-standard history card (PR and QA)

User-approved reference: International Day of Sport for Development and Peace. One source-aware detail structure for **all 1001 visible** days (when merged): at-a-glance, origins, original establishing body, purpose, facts, extended story, participation, related, sources. Six locale labels, no invented founding years/promoters. An exact-data-depth audit and nonpublishing 100-ID research queues distinguish visually present template sections from source-researched historical material. Full factual completion requires actual primary source work on each record; **not claimed by this PR**. [Scope and gates](docs/WORLD_DAYS_GOLD_STORY_TEMPLATE_20261201.md).

## 1 dicembre 2026 — Restyling 2027 Design-App, Wave 1 (PR in QA)

Implementata nella branch UI la direzione `STYLE-E Daily Editorial Color` di Design-App: tema Material 3 token-first e schermate Oggi/Scopri/Calendario/Giro del mondo, schede/hero e titoli in Dettagli/Salvati/Impostazioni. Palette approvata e colori delle categorie invariati. Nessun aggiornamento catalogo/storie/sincronizzazione/ads, nessuna dipendenza terza. Test Flutter/Web e visual QA su dispositivo sono gate separati, non certificati dalla sola PR. [Dossier](docs/WORLD_DAYS_DESIGN_APP_2027_WAVE1.md).

## 1 dicembre 2026 — Fast Track IA 3.0 supera 1.000 candidate giornate visibili (PR, non ancora merge)

La tranche incrementale `Global41` aggiunge **41 giornate source-bound** a 964 record già integrati, per un **target di 1005 record canonici e 1001 visibili**, subordinato alla CI exact-head PASS e al merge della PR. Ogni nuova giornata ha una fonte originale dell'ente promotore, date verificate 2026–2028, titoli nelle sei lingue e un breve testo editoriale IA originale per lingua (**246**). Le campagne NGO/istituzionali non vengono dichiarate giornate ONU. Evitate due identità già esistenti (World Metrology Day e International Coffee Day), lasciata la precedente International Cat Day in HOLD. Gli ID dei 424 storici e tutte le esclusioni sono immutati. Nessun deploy Web/Play, firma Store o collaudo fisico autorizzato. Prove e fonti: [Dossier Global41](docs/FASTTRACK3_PRIMARY_GLOBAL41_20261201.md).

## 1 dicembre 2026 — Fast Track IA 3.0, lotti originator (PR in verifica)

Dopo il merge #268 (954 record, 950 visibili, 7 giorni aggiunti con 42 testi in sei lingue), è stato preparato un terzo lotto source-bound di **11 nuove segnalazioni originator-first-party**: 10 ammissibili dopo QA, una (International Cat Day) trattenuta in HOLD per documento primario PDF non recuperabile direttamente. Record con promotori ONG/istituzioni, non giornate ONU. Sono stati prodotti **66 testi multilingua**, di cui **60 candidati per importazione**. Il nuovo stage aggiunge 10 ID con annualità 2026–2028, senza riprocessare le 424 storie storiche; **target condizionato alla CI: 964 record base / 960 visibili**. Nessun deploy pubblico né release Play. Dettagli: [Fast Track 3 NGO11](docs/FASTTRACK3_ORIGINATOR_NGO11_20261201.md).

## 1 dicembre 2026 — Ammissione incrementale Fast Track IA 3.0 (in PR, subject to CI)

Proposta di **2 nuove identità UNESCO** con fonti primarie e 12 narrazioni EN/IT/ES/FR/DE/PT: World Greek Language Day (9 febbraio), International Taijiquan Day (21 marzo). Una ledger di ammissione indipendente dalle bozze research-only e uno stage additive dopo i 947 gate storici preparano il content pack a **949 record base / 945 visibili**, solo se i test e l'import reale sul commit della PR confermano il risultato. L'iniezione è idempotente rispetto alla generazione legacy e non elimina i 947 record originali. AppLab/Android e pubblicazione Store restano gate separati; nessun deploy Web automatico.

## 1 dicembre 2026 — cinque nuove ricerche istituzionali, NON cinque giorni pubblicati

Le sette fonti WHO/UNESCO riconciliate nella PR #262 contengono **due identità corrispondenti a titoli canonici esistenti** e **cinque lead senza corrispondenza diretta di titolo**. Per questi cinque è stato predisposto un unico batch Fast Track **research-only** con regole 2026–2028, URL primari WHO/UNESCO, titoli e brevi narrazioni in sei lingue, **30 bozze editoriali non pubblicate**. Attesa CI exact-head; non aggiungere cinque ai 947 ID di base e non certificare fonti, nomi o traduzioni automaticamente. Contesto, fonti e gate: [Dossier WHO/UNESCO](docs/WORLD_DAYS_WHO_UNESCO_FIVE_RESEARCH_DOSSIERS_20261201.md). Per superare **1.000 ID visibili** a partire dai 943 correnti servono almeno **58** nuovi giorni verificati, non solo 53.

## 1 dicembre 2026 — Stato corrente World Days / roadmap 10 step (verificato su main 30/11)

**Baseline:** `main@5a023babb04380ea6413854a26983fefb3d67388`, Development checks [#46531697039](https://github.com/riccardopinato/World-Days/actions/runs/46531697039) PASS e Qwen read-only [#46532197031](https://github.com/riccardopinato/World-Days/actions/runs/46532197031) PASS. La vecchia previsione **301/428** riportata più sotto è SUPERATA: il successivo import effettivo ha raggiunto **424/428**, ossia **424/424 ID della coorte ancora in-scope**. Gli altri **4** sono esclusioni deliberate documentate dal ledger, non lavoro editoriale mancante. Base generata **947 ID**, quattro esclusi dalla visibilità; catalogo originale **1111** / **164** altre esclusioni. Content pack **`2026.11.30.62`**. Nessuna certificazione Play/device ricavabile da questi numeri.

**Tranche operativa:** reporter di copertura dal runtime, orchestratore Fast Track multi-batch research-only (20×50 max, 1–4 worker), screening canonico delle sette fonti WHO/UNESCO, prove CI, restyling incrementale di Oggi/Scopri/Calendario/Giro del mondo e salvataggio rapido del giorno principale. **Non confondere codice in PR con implementazione già integrata in main.** Per dettaglio, limiti e dieci criteri di chiusura vedere [Roadmap10 01/12/2026](docs/WORLD_DAYS_ROADMAP10_EXECUTION_20261201.md).

**Ancora da completare:** 53+ nuove giornate realmente distinte con fonti, sei lingue e approvazione di ammissione; schede originali dei nuovi ID; redesign completo; evidenze fisiche APK/Play/AdMob/retention. Le sette fonti archiviate non sono sette giorni nuovi finché l'inventario non ne prova l'assenza. Tutte le release restano protette dai normali gate.

## 30 novembre 2026 — PR #248: riconciliazione post-import, sei ID già completi

Il test reale del primo head della PR #248 ha confermato **85 candidati, 79 importati, 6 HOLD_ALREADY_RICH, totale 301/428**. Le sei nuove narrazioni erano basate su fonti primarie e correttamente tradotte, ma gli ID erano già approfonditi in tutte le sei lingue nel catalogo di partenza: non vanno conteggiati di nuovo né usati per sovrascrivere contenuti esistenti. Sono state trasferite in `data/editorial/research/curated_428_nonpromoted_20261130/` e registrate in un ledger research-only.

Il manifesto runtime ora propone **79 fonti** (78 precedenti + sola nuova `france-victory-1945-day`), pack `2026.11.30.9`. Obiettivo **301/428**, **127** contestuali, **0 HOLD**, soltanto dopo nuova CI exact-head PASS e merge. Il precedente obiettivo 307/428 sotto è **superato e non valido**. Nessuna release pubblica.

## 30 novembre 2026 — Nuovo lotto editoriale di sette storie (PR #248, ancora in verifica)

La PR #248 propone sette dossier indipendenti con **42 testi EN/IT/ES/FR/DE/PT**, tratti da fonti istituzionali francesi, lituane, tedesche, argentine, portoghesi e croate. Ogni dossier conserva URL e fonte linguistica, origine documentale, QA traduttivo degli anni e hash Git bloccato; gli anni storici non sono automaticamente anni di istituzione delle festività. Il manifesto passa **da 78 a 85 proposte** e il content pack a `2026.11.30.9`. **307/428** specifiche e **121** contestuali sono una previsione, non un risultato: contare esclusivamente il runtime import e 0 HOLD dopo CI verde exact-head, review e merge. Nessun rilascio APK, Web o Play.

## 30 novembre 2026 — Correzione coorte Yemen nella PR #247

La prima CI dopo la riparazione dell'URL di Gambia era PASS ma mostrava **Yemen in HOLD_CANONICAL_COHORT_MISMATCH**: il dossier dichiarava coorte 4 mentre la coda canonica `cohort_05_ordered_ids.json` stabilisce coorte 5. Allineato il dato alla coorte reale, senza modificare la data del 22 maggio né la storia verificata dalle fonti ONU e governative. Fonte SHA, manifesto, registro review e test di regressione sono stati ripinnati. Il conteggio atteso 300/428 è subordinato al nuovo runtime PASS sull'esatto head e al merge.

## 30 novembre 2026 — Cinque origini secondarie: Yemen sostituisce Timor Est non autorizzato nel lotto

**Correzione preflight #247:** il manifest preliminare conteneva `tl-dfat-national-day`, presente nella ricerca storica ma **non** nella coda Fast Track autorizzata. Il gate lo ha respinto, come previsto; il dossier di Timor Est viene conservato in `data/editorial/research/qwen_secondary_tl_restoration_sources_20261130.json` come sola ricerca, non nel manifesto. Al suo posto è stato verificato `ye-dfat-national-day` (**22 maggio 1990**, unificazione della Repubblica Araba dello Yemen e della Repubblica Democratica Popolare dello Yemen, ONU + legge nazionale sul giorno della Repubblica). Le cinque storie ora candidabili restano Kazakistan, Sri Lanka, Monaco, Macedonia del Nord e Yemen; Gambia si aggiunge come recupero da fonte specifica. Importo solo con CI exact-head PASS.

## 30 novembre 2026 — Nuove cinque storie Qwen da fonti primarie + Gambia (PR in verifica)

La PR precedente ha superato CI ma ha lasciato **Gambia** in HOLD per un URL FAQ governativo troppo breve e generico; l'importazione effettiva era **294/428** storie d'origine specifiche con **134** contestuali, pack `2026.11.30.7` (non 295). La nuova fonte è il profilo ufficiale del Paese `gambia.gov.gm/gambia-app/about-gambia/country-profile/`; rimangono inalterati i fatti istituzionali **1965** indipendenza e **1970** repubblica, verificati dalla Commissione elettorale governativa. Manifesto e registro Qwen hanno SHA corretti.

Preparati **cinque dossier nuovi con 30 testi EN/IT/ES/FR/DE/PT**, derivati da fonti istituzionali *indipendenti* dalle bozze Qwen secondarie: **Kazakistan** (25 ottobre **1990** dichiarazione di sovranità, distinta dall'indipendenza del **1991**), **Sri Lanka** (4 febbraio **1948**, Dominion di Ceylon), **Monaco** (19 novembre, ordinanza del **1951**, festa dal **1952**, cerimonia del **1949**, non anniversario dell'indipendenza), **Macedonia del Nord** (referendum 8 settembre **1991**, senza percentuali non verificate) e **Yemen** (unificazione **22 maggio 1990**; il dossier Timor Est è conservato come sola ricerca perché fuori dalla coda autorizzata).

Il registro `data/editorial/reviews/qwen_secondary_five_primary_rewrites_20261130.json` conserva la provenienza delle cinque ricerche, esatti SHA e la distinzione dalle bozze Qwen originali, che rimangono in HOLD. Un nuovo gate dell'importatore richiede **corrispondenza esatta ID/SHA/6 lingue/fonti/anni** per ogni dossier riscritto e nega l'uso dei vecchi draft. Sono cinque ID nella coorte prioritaria, nessun nuovo canonical ID e nessuna nuova attestazione umana esterna.

**Solo dopo CI exact-head PASS e merge**: esito atteso **300/428** specifiche, **128** contestuali e pack `2026.11.30.8`; nessuna release pubblica eseguita.

## 30 novembre 2026 — Ultimi cinque originali istituzionali Qwen del pilot 36 (PR in verifica)

Preparati e revisionati **Barbados, Camerun, Gambia, Mauritius e Pakistan** in sei lingue, **30 nuovi testi**, con fonti governative e archivi istituzionali. Barbados: **30 novembre 1966** indipendenza e **30 novembre 2021** repubblica. Camerun: **20 maggio 1972** referendum per lo Stato unitario, distinto dalla decolonizzazione. Gambia: **18 febbraio 1965** indipendenza e **24 aprile 1970** repubblica. Mauritius: **12 marzo 1968** indipendenza e **12 marzo 1992** repubblica. Pakistan: **23 marzo 1940** Risoluzione di Lahore, **14 agosto 1947** indipendenza, **23 marzo 1956** prima costituzione.

Tutti mantengono origine, impronte Qwen, QA esatto, HOLD dei file originari e campo `documentedIntroductionYear=null` per non inventare anni d'istituzione. Il manifesto aggiunge cinque source blob SHA, salendo da 68 a **73**; il registro di originali istituzionali revisionati sale da 31 a **36/36**, senza certificazioni professionali esterne. La pagina PDF della Presidenza camerunese è stata consultata tramite testo indicizzato ma la cattura visiva non è disponibile; l'evento è corroborato da CRTV. Le **bozze Qwen da fonti secondarie** rimangono in HOLD, distinte dal pilot degli originali istituzionali.

**Atteso solo dopo CI exact-head e merge:** pack `2026.11.30.7`, **295/428** storie d'origine specifiche, **133** contestuali, su 947 ricorrenze × 6 lingue. Nessuna release pubblica eseguita.

## 30 novembre 2026 — Cinque origini nazionali Qwen revisionate (PR in verifica)

Riesaminati **Qatar, Serbia, Sudan, Senegal e Ciad**, tutti con documentazione istituzionale e **30 testi indipendenti EN/IT/ES/FR/DE/PT**. Qatar: Diwan dell'emiro, 18 dicembre **1878** e corretta identità di Jassim bin Mohammed bin Thani. Serbia: governo nazionale, **1804** Orašac e **1835** Costituzione di Sretenje a Kragujevac. Sudan: governo britannico + archivio ONU, condominio anglo-egiziano e **1º gennaio 1956**. Senegal: presidenza e RTS, accordi **4 aprile 1960**, Federazione del Mali **20 giugno** e Stato senegalese **20 agosto**. Ciad: **11 agosto 1960** confermato da fonti governative e ONU; la pagina completa della Primatura è HTTP 403 ma l'estratto pubblico è corroborato da altre fonti ufficiali. Gli anni storici non sono automaticamente anni di introduzione delle festività.

Il manifesto cumulativo sale a **68** dossier con SHA immutabili; le review di origini istituzionali complete salgono a **31**, con zero HOLD fattuali *in quel registro*; restano altri originali nel pilot non approvati e le bozze Qwen secondarie in HOLD. Nuovi test semantici per Paesi, date, terminologia storica e cinque lingue tradotte. **Proposta, non ancora runtime certificato**: pack `2026.11.30.6`, **290/428** storie d'origine specifiche, **138 contestuali** dopo CI exact-head e merge. Nessuna release pubblica; nessuna certificazione umana esterna.

## 30 novembre 2026 — Egitto e Dominica: recupero Qwen con fonti costituzionali e governative (PR in verifica)

Rivisti e riscritti **12 testi EN/IT/ES/FR/DE/PT** per `eg-dfat-national-day` e `dm-dfat-national-day`, con controllo diretto delle fonti ufficiali **State Information Service egiziano** e **Commonwealth of Dominica Constitution Order 1978, S.I. 1978/1027**. L'Egitto distingue la Rivoluzione del **23 luglio 1952** dalla proclamazione della repubblica del **18 giugno 1953**, senza confondere SIS e intelligence; Dominica è distinta dalla Repubblica Dominicana e ottiene indipendenza con la nuova costituzione operativa il **3 novembre 1978**. Anni di istituzione delle festività non dedotti. Nuove impronte SHA e test di regressione su istituzioni, Paesi e date; registro previsto 26 revisionate, 5 HOLD fattuali restanti.

Il lotto importabile è solo una **proposta in PR**: CI exact-head, review e merge devono ancora confermare il passaggio da **283 a 285/428 storie specifiche**, con **143** contestuali e pack `2026.11.30.5`. Nessun rilascio Web o APK pubblico, né certificazione umana esterna.

## 30 novembre 2026 — Uganda e Honduras + 10 lead Qwen istituzionali (PR in verifica)

Preparate **due storie specifiche con 12 testi EN/IT/ES/FR/DE/PT** per Uganda (indipendenza 9 ottobre 1962, Parlamento nazionale) e Honduras (proclamazione centroamericana 15 settembre 1821, documenti giunti a Gracias il 22 settembre, Diario Nacional). Corrette le bozze Qwen con errori di geografia, lingue e cronologia, senza introdurre anni di istituzione non documentati. Nuovi SHA immutabili, registro review ampliato a 24 ID con 7 HOLD fattuali residui, test d'identità storica e lingua.

In parallelo censiti in `data/editorial/reviews/qwen_secondary_10_primary_leads_20261130.json` i **10 draft secondari ancora in HOLD per verifica diretta**, con una fonte istituzionale e specifici rischi semantici per ciascuno (Nepal, Monaco e Kazakhstan richiedono correzioni dell'origine stessa). Questo triage **non pubblica e non certifica** alcuna bozza secondaria. Pack proposto `2026.11.30.4`, **283/428** storie specifiche e **145 contestuali** solo dopo CI exact-head e merge. Nessun rilascio Web/Android/Store.

## 30 novembre 2026 — Revisione mirata Qwen: Guinea Equatoriale e Guatemala (PR in verifica)

Corrette le bozze storiche di `gq-dfat-national-day` e `gt-dfat-national-day` in **EN/IT/ES/FR/DE/PT** (12 testi complessivi): le traduzioni Qwen precedenti scambiavano Guinea Equatoriale con Ecuador e Guatemala con Guinea. Ricontrollati direttamente i documenti di **ONU/DPPA**, registro ONU degli Stati membri, **Banco de Guatemala** e **Congreso de Guatemala**. La dichiarazione guatemalteca del **15 settembre 1821** resta distinta dall'indipendenza centroamericana del **1º luglio 1823**; il **12 ottobre 1968** della Guinea Equatoriale resta distinto dall'ammissione alle Nazioni Unite. Aggiunti review ledger, pin SHA e regressione semantica fail-closed. **Promozione proposta, non ancora certificata da CI e merge**: da 279 a 281 storie specifiche / 428 e da 149 a 147 contestuali, pack proposto `2026.11.30.3`. Nessuna release pubblica.

## 30 novembre 2026 — Importazione mirata di cinque storie e ripristino Qwen (PR #240–241)

**Baseline verificata su main prima della PR #241:** 947 schede × 6 lingue; **274/428** storie d'origine specifiche integrate e **154** ancora contestuali. La [PR #240](https://github.com/riccardopinato/World-Days/pull/240) ha corretto il censimento Qwen che interpretava cinque voci del manifesto ancora in HOLD come già pubblicate; il controllo deve distinguere sempre l'esito reale dell'importatore dalla sola presenza nel manifesto.

La **PR #241** propone cinque dossier già esistenti, con testi rivisti in EN/IT/ES/FR/DE/PT e fonti istituzionali controllate: `ki-dfat-national-day`, `lc-dfat-national-day`, `sb-dfat-national-day`, `tv-dfat-national-day`, `vu-dfat-national-day`. Sono state corrette **25 traduzioni** con errori di geografia, istituzioni e terminologia storica; per Vanuatu è stato inoltre precisato l'originale inglese e verificata la fonte parlamentare insieme alla cronologia del Commonwealth. Manifesto e registro di revisione contengono i nuovi SHA esatti; ogni altro dossier in HOLD rimane escluso. Il pack proposto è `2026.11.30.2`, con risultato **atteso e non ancora certificato** di **279/428** integrati e **149** da approfondire. Non equivale a rilascio Web, Android o Store: solo CI esatta, revisione e merge autorizzano il conteggio effettivo.

## 30 novembre 2026 — Recupero massivo Qwen (169 ID)

Il nuovo percorso di recupero riconcilia l'intero backlog **169 ID** e traduce in parallelo i **36 originali già fondati su documentazione istituzionale (22 EN, 3 ES, 4 FR, 5 AR, 1 SR e 1 PT)**, che non coincidono con i 133 ID Qwen di ricerca secondaria ancora aperti. Nessuna pubblicazione automatica: i testi tradotti entrano in un ledger separato con HOLD per fonti e QA da rivedere. [Contratto del recupero](docs/FASTTRACK_QWEN_169_RECOVERY.md).

## 29 novembre 2026 — Quattro storie Qwen corrette con fonti istituzionali (PR #235)

Dai quattro record che avevano superato il solo QA strutturale Qwen sono stati ricostruiti **4 dossier editoriali nuovi, con 24 testi EN/IT/ES/FR/DE/PT** verificati su fonti governative e ONU. Bosnia-Erzegovina (25/11, 1943), Isole Cook (04/08, 1965), Ecuador (**24/05**, Battaglia di Pichincha 1822, non la distinta data del 10 agosto) e Guinea-Bissau (24/09, proclamazione 1973 distinta dal riconoscimento del 1974). Importazione tramite manifest SHA-pinned e controlli app/rilascio, senza certificati umani esterni e senza deploy automatico. Se CI e merge hanno esito positivo, la coda editoriale pendente si riduce da **173 a 169**. Dettagli: [QWEN_INSTITUTIONAL_FOUR_20261129](docs/QWEN_INSTITUTIONAL_FOUR_20261129.md).

## 29 novembre 2026 — Qwen Fast Track IA 2.0: pipeline parallela di verifica e traduzioni

In implementazione controllata: seconda corsia GitHub Actions che riceve le bozze Qwen, verifica pertinenza delle fonti/anni, avvia IT/ES/FR/DE/PT in parallelo e produce un ledger cumulativo di QA senza pubblicazione automatica. Ogni bozza mantiene il fingerprint; record non pertinenti o traduzioni non sufficienti restano in HOLD. Lo stato operativo sarà confermato solo dalla CI e da un workflow reale. Specifica: [FASTTRACK_QWEN_EDITORIAL_V2](docs/FASTTRACK_QWEN_EDITORIAL_V2.md).

## 27 novembre 2026 — Fast Track IA: due ricorrenze ceche con verifica della fonte primaria

**PR #164 (proposta per main, non un rilascio):** due origini storiche individualmente revisionate dall'IA secondo App Factory Core v27 e verificate con fonti puntuali: l'adesione della Repubblica Ceca alla NATO il **12 marzo 1999** e all'Unione europea il **1° maggio 2004**. Il §4 della legge ceca 245/2000 riconosce entrambe le date come giornate civiche significative; la seconda coincide separatamente con la festa del Lavoro. Documenti, sei traduzioni e decisioni sono registrati nel ledger `data/editorial/reviews/curated_428_fasttrack_czech_civic_ai_review_20261127.json` con SHA dei dossier originali.

**Conteggi attesi nella build della PR:** 947 schede in ciascuna delle sei lingue, **521 storie d'origine specifiche** (519 preesistenti + 2) e **426 schede contestuali** ancora da approfondire. Nessun nuovo ID; i 98 altri dossier della coorte 01 restano bozze nella PR #156. La verifica automatica dei 100 ID è distinta dalla revisione storico-fattuale. Nessuna certificazione umana dichiarata.

Il processo idempotente e fail-closed `tool/promote_curated_428_fasttrack_reviewed.py` verifica il ledger e importa **solo** gli ID AI-reviewed dopo la generazione del catalogo, quindi `tool/validate_fasttrack_curated_428_promotion.py` verifica sei lingue, provenienza e testi della data. Il passaggio è collegato a **Development checks**, **Deploy Web Preview**, **Production Android Release** e **Signed Android QA**. Questi ultimi workflow restano a esecuzione manuale e soggetti alle rispettive protezioni; la CI del ramo non equivale a rilascio pubblico. Versione contenuto prevista: `2026.11.27.1`.

---

## 19 novembre 2026 — Copertura titoli offline in tutte le sei lingue

Completata l'ultima revisione dei titoli che risultavano identici all'inglese: **50 giornate civiche ufficiali della Corea del Sud** (fonte Ministry of Interior and Safety) localizzate in IT/ES/FR/DE/PT, oltre alla dicitura tedesca di *Safer Internet Day*. Si aggiungono **251 stringhe** alle 1.795 precedenti: **2.046 nuove localizzazioni di titoli** in totale; **409 ricorrenze nazionali/culturali con nuove cinque traduzioni** e una ricorrenza globale con un aggiornamento tedesco.

L'audit di tutti i **947 ID** mostra come sola identità inglese residua il nome storico proprio **«Sette Giugno (Malta)»**, mantenuto nelle lingue in cui non necessita di traduzione; il francese ha già un titolo differente. Quindi **zero fallback inglesi impropri rilevati** nei titoli per IT/ES/FR/DE/PT. Canonical EN e ID invariati, anno d'istituzione mai inventato, archivi di 164 record non pertinenti preservati. La versione dei dati offline/OTA diventa `2026.11.19.6`.

La presenza di descrizioni in **947 × 6 lingue** è completa per il catalogo consumer, ma rimangono **428 schede contestuali** senza una specifica ricerca storica individuale dell'origine; la revisione dei titoli non cambia tale status, né fabbrica 428 nuove storie.

## 19 novembre 2026 — Terza wave di titoli nazionali, 103 × 5 lingue

Aggiunte e versionate altre **515 traduzioni di titoli** (103 ID × IT/ES/FR/DE/PT): **62** giornate e commemorazioni istituzionali di Slovacchia, Repubblica Ceca, Polonia, Svezia, Norvegia e Finlandia (Wave09) e **41** ricorrenze civiche filippine (Wave10). Gli **11** compleanni/onomastici reali e i **9** anniversari biografici filippini di queste wave rimangono esclusi, non rivivono. Titoli source-linked in `data/editorial/localizations/market_wave09_62_sixlocale_20261119.json` e `ph_wave10_41_sixlocale_20261119.json`.

Totale al PASS/merge della terza wave: **359 ID** con titoli nuovi localizzati nelle cinque lingue non inglesi (**1.795 nuove stringhe** sommando le wave precedenti), **947/947 schede con corpo multilingue**, **519 più approfondite** e **428 con storia d'origine individuale ancora da ricercare**. Gli eventuali titoli ancora identici all'inglese sono censiti dal report (un nome proprio identico può comunque essere corretto). Pipeline offline e contenuto OTA aggiornati alla versione `2026.11.19.5`, con QA di parità e senza toccare i record fonte archiviati.

## 19 novembre 2026 — Seconda pulizia + 1.280 traduzioni reali di titoli

Dopo l'esclusione dei 153 anniversari biografici PH, una seconda scrematura archivia altri **11** compleanni/onomastici di singoli reali (6 SE e 5 NO): i calendari di esposizione della bandiera restano fonti archiviate, ma le loro date personali non vanno confuse con giornate mondiali o con festività civiche generali. Il catalogo consumer scende **da 958 a 947 ID**, sempre presenti nelle sei raccolte editoriali. I **164 ID esclusi** restano consultabili nelle fonti sorgente `data/market/`; 519 articoli precedenti più approfonditi sono conservati, mentre **428** sono ancora descrizioni contestuali senza ricostruzione individuale dell'origine storica.

Completate e versionate **1.280 nuove traduzioni di titoli** in IT, ES, FR, DE, PT per **256 ID nazionali/culturali**: 156 date diplomatiche DFAT, 57 feste del calendario UE EURES e 43 periodi/campagne culturali NCCA delle Filippine. Titoli inglesi e ID immutati; gli esonimi dei Paesi provengono dai dati internazionali ICU/CLDR generati una tantum e registrati in JSON offline. Le schede contestuali con il vecchio titolo inglese vengono aggiornate nelle stesse lingue. Restano eventuali altri titoli da localizzare: l'audit genera il conteggio dei fallback inglesi residui, senza confonderli con la copertura editoriale (947/947 schede con corpo in sei lingue).

Lotti disgiunti per **428** ricorrenze in attesa di una storia d'origine specifica: 100/100/100/100/28, per Paese. Questi sono pacchetti di ricerca, non nuove storie certificate o integrate. Target condizionato a CI exact-head/merge della relativa PR.

## 19 novembre 2026 — Audit totale catalogo e pulizia biografie (nuovo perimetro)

Il catalogo sorgente censisce **1.111 ID**, mentre il catalogo **pubblicato nell'app** ne include ora **958**: esclusi con filtro deterministico **144 anniversari personali di nascita/morte Wave11 + 9 Wave10**. Sono storie da almanacco biografico, non giornate mondiali o ricorrenze civiche con un'autonoma designazione; restano archiviate con fonti e motivazione. Le vere giornate nazionali dedicate a una persona non sono automaticamente escluse. Fonte normativa: [Catalog Relevance Policy](docs/CATALOG_RELEVANCE_POLICY_20261119.md).

**Contenuti al traguardo di questa PR, subordinati a CI/merge:** 958/958 schede descrittive presenti in **EN, IT, ES, FR, DE, PT**, 0 ID senza editoriale, **519** precedenti editoriali più approfonditi preservati e **439** schede contestuali ancora da approfondire nella specifica origine storica. Il risultato non equivale a 958 storie d'origine individuali ricercate. Le fonti dei 1.111 candidati restano archiviate, non pubblicate integralmente.

Allineati generatori, catalogo offline, indice date, origine, content pack remoto, CI Web e build Android. I controlli anti-reinserimento mantengono l'esclusione anche alle rigenerazioni successive. Stato conclusivo solo dopo controlli GitHub sul commit finale.

## 19 novembre 2026 — Wave storiche individuali e coda massiva per Paese

**Dodici** schede descrittive precedenti sono state sostituite con storie d'origine individuali, documentate e scritte in **EN, IT, ES, FR, DE e PT**: due ricorrenze tedesche, due italiane, tre portoghesi, tre spagnole, Windrush Day britannico e Juneteenth statunitense. Sono ricostruiti separatamente evento storico, istituzione formale e motivo della data, dalle leggi e dagli atti ufficiali citati per ogni ID in `data/editorial/published/origin_enrichment_12_*.json`. I controlli includono anno dalla fonte, sei lingue, deduplica e status AI source-reviewed con disclosure nel dettaglio.

**Contatore previsto dopo CI e merge:** 1.111/1.111 ID con contenuti in sei lingue; **519** articoli non meramente contestuali (507 preesistenti + 12 nuovi); **592** schede contestuali ancora da trasformare in storie d'origine specifiche. La copertura di 1.111 non va confusa con 1.111 ricostruzioni storiche. Il controllo massivo ha trovato solo **12/604** ID con anno d'istituzione già collegato a fonte nel catalogo; la carenza di anno non costituisce prova che l'evento sia privo di storia, ma richiede nuove ricerche.

Il backlog storico residuo è partizionato automaticamente per Paese in sei code **100/100/100/100/100/92**, prodotte da `tool/queue_remaining_592_origins.py`, pronte a corsie indipendenti senza duplicazioni e senza dichiarare falsamente completate le ricerche. Le corse generate non sono pubblicazioni storiche. Nessun deploy automatico.

## 19 novembre 2026 — Fast Track parallelo: 604 schede contestuali × 6 lingue

Nuova corsia massiva **6 lotti da 100 ID + 1 da 4**, con sette task locali di elaborazione contemporanea su ID canonici disgiunti. Importazione deterministica e deduplicata dopo i **507 articoli storici/editoriali preesistenti**. Contenuto nel dataset e Web pack: titolo localizzato, narrazione contestuale, anno di introduzione se noto (altrimenti *), data valida per il 2026, ente riportato nel catalogo, tre fatti di catalogo, collegamento alle fonti canoniche e due inviti ad approfondire, nelle sei lingue EN/IT/ES/FR/DE/PT.

**Distinzione editoriale obbligatoria:** le **604 nuove schede sono contestuali e basate sui metadati del catalogo**, non 604 narrazioni storiche di origine ricostruite singolarmente. Il nuovo stato `AI_CONTEXTUAL_SIX_LOCALE` presenta nell'app un avviso localizzato; non devono essere indicate come storie d'origine verificate. La copertura *descrittiva* dei 1.111 ID in tutte le lingue è un obiettivo condizionato a CI e merge, non una dichiarazione di verifica storica individuale. Si continua a sviluppare gli approfondimenti storici veri per i 604 ID con questa modalità a lotti paralleli.

La pipeline aggiorna `tool/fasttrack_parallel_604_contextual.py`, `tool/validate_fasttrack_parallel_604.py`, sei destinazioni editoriale, CI/Web/Android e limite del content pack a 16 MiB. Nessun rilascio store automatico.

## Wave21 Fast Track — cinque nuove storie in sei lingue (19 novembre 2026)

Nuovo blocco **5 ID unici** in EN/IT/ES/FR/DE/PT: `mexico-constitution-day`, `no-constitution-day`, `constitution-day-spain`, `pl-constitution-day`, `hr-statehood-day`. L'importazione avviene **dopo** la pipeline esistente dei 502; il nuovo test impone **507/1.111 completi, 0 solo IT/EN, 604 in sospeso**. Le fonti sono i rispettivi governi/parlamenti; i testi sono stati creati e ricontrollati con IA senza fingere revisioni professionali esterne. La fonte e le sei traduzioni sono in `data/editorial/published/wave21_fasttrack_first5_six_locale_20261119.json`.

Questa sezione descrive il target della PR finché non risulta CI PASS e merge su main; nessun deploy pubblico automatico.

## Stato editoriale corrente — 19 novembre 2026

**502/1.111 articoli completi in sei lingue; 0 solo IT/EN; 609 ID ancora senza storia editoriale completa.** Contare solo gli ID canonici unici su `main`, non le PR sorgente o le traduzioni come nuove storie. I 626 senza ricerca storica specifica sono una metrica diversa. I blocchi già pronti Wave20/PH-KR-CA/top-five sono inclusi nei 502. La prossima wave deve produrre solo contenuti mancanti usando il [prospetto editoriale pulito](docs/WORLD_DAYS_EDITORIAL_CLEAN_STATUS_20261119.md) e il Fast Track IA del Master Core; QA dei fatti e traduzioni, merge con CI, nessun certificatore professionale esterno obbligatorio per normali testi descrittivi.

## 15 November 2026 — CLOSED: 183/183 historical dossiers AI-certified in six locales, integrated into main

- **Merged:** [World Days PR #138](https://github.com/riccardopinato/World-Days/pull/138); protected `main` commit `8be150f39c83df90365fdd935382179713282d28`.
- 183 existing EN/IT source-researched stories passed source-identity, date/resolution, language, AI translation and separately inferred ES/FR/DE/PT semantic-review gates; 182 needed 728 new translations and one original Irish St Brigid record already had its four language drafts preserved.
- Result in **all six locales (EN/IT/ES/FR/DE/PT): 502 Rich Editorial IDs** = 56 original accepted + 173 country AI certified + 90 original six-locale AI source reviewed + 183 newly AI translation reviewed. **0** English/Italian-only preview cases remain. Exactly **485 distinct historical original dossiers** are covered; entire canonical catalog **1,111 unchanged**. The additional existing rich articles overlap research IDs and must not be summed as new source histories.
- Source review evidence: `data/editorial/published/ai_183_sixlocale_reviewed.json` (Git blob `4881950c43074159aba7327a4cad96622999ed69`). [AI 183 run #43663911118](https://github.com/riccardopinato/World-Days/actions/runs/43663911118) passed **183/183**, with second AI inference on a pinned, hash-validated ES→EN model. Review logs record source-specific correction of three malformed UN founding resolution references and one wrong French sentence in International Tea Day.
- **Exact-head CI passed:** [Development checks run #43667518738](https://github.com/riccardopinato/World-Days/actions/runs/43667518738): Python dataset/localization/provenance tests, `AI183_SIX_LOCALE_RUNTIME_PASS`, Flutter analyze, **201 Flutter tests**, **9 Rome civil-date tests**, and Flutter Web release build.
- Content pack `2026.11.15.4`, 6,756,834 bytes, SHA-256 `dde5f60c98309bc0c8eb6b927eaf97d0f97f75cfd03e82cdfc5344925e13a262`; transport bound adjusted to **9 MiB** in both Flutter and source tests. Content source metadata are pinned in the audited original source files; remote payload strips redundant provenance only, not editorial prose.
- **Status boundary:** This is source and translation **AI certification only**, **0 independent qualified human signoffs** and no claim that every upstream official URL was individually refetched on 15 November. **No APK, Google Play, or public Web Preview deployment** occurred; Flutter CI build is distinct from public release. Seven separate Philippine legal/source holds remain outside the imported histories, and 626 canonical IDs outside the 485 already-researched original histories still await research.

## 15 November 2026 — 183/183 prewritten stories AI source+translation reviewed (READY FOR CI; not yet merged)

- **AI editorial review completed for all 183** previously researched EN/IT-origin dossiers; 182 needed ES/FR/DE/PT translations (728 new texts), while one Irish St Brigid statutory holiday already had 4 original-language drafts, preserved in the publication importer.
- Source/six-locale reviewed pack **`data/editorial/published/ai_183_sixlocale_reviewed.json`**, Git blob `4881950c43074159aba7327a4cad96622999ed69`, 183 distinct IDs, 6 languages per record, individual original Git source SHA and source URLs, pinned neural model versions and hashes, per-locale AI reviewer evidence.
- GitHub Actions [source/translation review run #43663911118](https://github.com/riccardopinato/World-Days/actions/runs/43663911118) succeeded with **`AI183 COMPLETE: 183/183`** and independent isolated ES->EN model recomputation **`183/183`** after the original ES backtranslation metrics failed closed. No synthetic QA scores were inserted.
- Original source-confirmed defects repaired in the review copy: FAO fisheries day PT `A/RES/72/72`, World Television Day PT `A/RES/51/205`, International Tea Day FR `A/RES/74/241`, and mistranslated French reference to alcohol in a tea-history sentence. Every unmodified English/Italian source remains pinned; unresolved/unknown first-observed dates are not fabricated.
- Implementation code is **staged on draft PR #138, not yet on `main`**: `tool/publish_ai_183_translations.py`, `tool/validate_ai_183_translations.py`, Flutter UI/test integration and content-pack version `2026.11.15.4`. Full product CI exact-head checks and main merge remain outstanding. Target after all gates: **502** six-locale rich articles, **0** only-bilingual previews among the 485 original historical dossiers, unchanged catalog `1,111`.
- **Certification scope strictly AI** (neural translation, independently re-inferred source semantics, language, years, resolution and provenance parity), no independent human native-language/history review and no automatic Web/Play release. The original individual institutional URLs are preserved but were not all individually re-fetched this run.

## 15 November 2026 — AI-only six-locale certification of 183 existing research stories (IN PROGRESS)

- Baseline: 325 original primary-source EN/IT research dossiers; 319 existing Rich Editorial articles in all six languages; 183 exact remaining original dossiers requiring Spanish, French, German and Portuguese.
- This task **does not author 183 new canonical stories**: it translates the four missing locales of the already-written original EN/IT histories.
- Implemented preparation tools: `tool/ai_183_translate.py` selects 183 exact ID-unmatched source dossiers, runs a locally downloaded neural ArgosTranslate model per language, independently back-translates purpose and facts through the inverse AI model, and emits four candidacy artifacts recording model versions and SHA-256.
- `tool/ai_183_review.py` imposes deterministic ID/source file identity, founding chronology/year/resolution parity, language classification, field/fact completeness and second-model roundtrip factual keyword checks. **Fail closed**: any case with quality or legal-source problems is explicitly HOLD, never marked complete.
- The build-time GitHub Action `.github/workflows/ai-183-generate.yml` runs ES/FR/DE/PT independently and writes the complete six-locale snapshot **only if all 183 pass**; no translation model or new paid remote provider is added to the Flutter app.
- **No AI certification, main merge, six-language runtime integration or public release is claimed until the generated artifacts and exact-head CI actually pass.** Existing 183 English/Italian previews remain visible until then.
- AI review here means **neural translation + independent inverse-neural check + chronology/source-field parity**. It is not qualified independent human native-linguist/history certification, and source URLs are not asserted to be individually re-fetched at this step.
- Target after complete review and publication follow-up: 502 six-locale Rich Editorial articles (319 existing + 183), 485 unique prewritten historical dossiers, zero bilingual-only previews, catalog 1,111 unchanged. Content pack size/format and Flutter tests must be requalified separately.

## 15 November 2026 — additional PR119 six-locale recovery (3 histories)

- Recovered three previously drafted and source-linked six-language histories without new authoring: `world-day-for-african-and-afrodescendant-culture` (UNESCO: 2019 designation, 2006 AU charter), `international-day-to-combat-islamophobia` (UN: 2022 designation, 2019 Christchurch remembrance, 2023 first observance), and `international-day-of-the-girl-child` (UN: 2011 resolution, 2012 first edition).
- Frozen source PR #119 at `3ece3c825efb6fe7e6ac42182c334e9dcd90f5f0`; three file SHA identities and **byte-equivalent EN/IT source records** verified against already merged wave05/wave09/wave17. Six language year sets agree.
- New audited import script `tool/publish_pr119_recovered_three.py`, additive after the 87 previous source-reviewed entries; no overwrite, original PR119 remains Draft. New richness target: **319 six-locale articles** (56 legacy + 173 AI-certified + 90 AI source-reviewed), with **183 remaining EN/IT-only previews**; historical union remains **485/1111** unique already authored IDs. Proposed content pack version: `2026.11.15.3`.
- No qualified external human factual/native-language certification, physical APK, Play production or Pages deployment is claimed. Remaining 183 drafts require genuine ES/FR/DE/PT translation and review before upgrading from explicitly labelled EN/IT preview to six-locale article. Seven PH source/identity holds stay separate.

### Verified merge and CI result — 15 November 2026

- **Merged to protected main:** [PR #135](https://github.com/riccardopinato/World-Days/pull/135), merge commit `647d894e5871a1c5e79eff35642be91e5007b28b`; PR exact-head `bc8c6faea86c57f88c6f6468c64495f5c3eed56b`.
- **CI passed:** [Development checks #1069](https://github.com/riccardopinato/World-Days/actions/runs/43660888145), including 485-identity inventory, 316 six-locale rich records, 186 source-research-only bilingual previews, 199 Flutter tests, 9 Rome-date tests, Flutter analyze and release Web compilation.
- **Content pack:** `2026.11.15.2`, **4,681,021 bytes** (strict 5 MiB cap unchanged); SHA-256 `72c4faeddc5d928e2b0120c02d2b9638eb039042cfa01e9a1c281f77982ca005`. Source SHA/URL metadata is preserved in repository ledger, stripped only as unused duplicate from remote transport.
- **Status caveat:** the prior 173 are AI editorial certified, 87 additional entries are AI-source-and-chronology reviewed in all six languages, while 186 remain individually source-researched bilingual notes awaiting ES/FR/DE/PT translations and further review. **No qualified independent human signoff asserted.**
- Seven Philippine legal/identity cases remain blocked outside the 485 prepared histories. No automatic production APK, Google Play or public Web Preview deployment performed.

## 15 November 2026 — All 485 prepared historical stories integrated on main (#135)

**Verified merged integration:** deduplicated historical coverage is **485 canonical IDs**: 325 source-linked EN/IT dossiers already in main + 173 prior AI certificates - 18 overlapped Wave20 IDs + five six-language dossiers from PR #122. The source notes were previously bundled but hidden by a rich-approval gate; they now have their own explicitly labelled read-only research-preview lane without granting human certification or a rich-editorial approval.

The full six-locale rich editorial pack grows from **229 to 316** (56 curated + 173 AI-certified + 82 previously prepared Wave20 translations + 5 top-country articles); 87 new additions are labelled **AI_SOURCE_REVIEWED_SIX_LOCALE**, not independent human certification. Remaining older bilingual-only originals are shown in EN/IT, and clearly fall back to English in ES/FR/DE/PT — never disguised as translated. Seven disputed Philippine IDs remain outside this scope. The canonical catalog remains **1111**; no unapproved release or human/physical QA claim.

Source-of-truth reconciliation and test gates: [485 prepared-history reconciliation](docs/WORLD_DAYS_485_PREPARED_RECONCILIATION_20261115.md), `tool/publish_prepared_sixlocale_87.py`, `tool/validate_prepared_485_reachability.py`, `tool/validate_origin_runtime_approval_gate.py`. Content pack version `2026.11.15.2`. Existing PRs #118/#119/#120/#122 remain independently gated, and no automatic Web/Play deployment is triggered.

---
## 15 November 2026 — Proposed 173 AI-certified six-language runtime editorials

- Proposed guarded import: **173 AI_CERTIFIED source-pinned records** across **CA 32 / KR 57 / PH 84**, after the existing 56 rich editorials. All six locales EN/IT/ES/FR/DE/PT remain native, local-first; resulting rich coverage is **229 editorial records** if tests and merge pass. The canonical observance catalog remains at **1,111 IDs**.
- Authoritative AI source-review ledger: `data/editorial/reviews/ph_kr_ca_173_ai_editorial_certification_20261114.json`. Four vendored import snapshots in `data/editorial/published/` preserve source PR/commit/blob/evidence identity; three publication caveats are explicitly tracked.
- Canada Raoul Wallenberg chronology is corrected to **2001 parliamentary recognition, first annual 17 January 2002** in six languages within the import copy; original source PR remains immutable. Panagyaman (2004) and W.A.T.C.H. (2009) retain the distinction between cultural recurrence and an unproven indefinite statutory or non-working national holiday.
- Exactly **seven source-blocked Philippine candidate IDs remain outside this 173-record import**. Existing rich stories, favorites and user data are not replaced; no speculative participation actions are added.
- New generator `tool/publish_ai_173_editorial.py` runs only after the existing 56-record editorial validators. `tool/validate_ai_173_publication.py` enforces 173 exact certified IDs, six locale parity, provenance and the three qualifications. Dataset/content-pack version planned: **2026.11.15.1**.
- **Not an APK/Store certification or an automatic web deployment.** CI, exact PR head checks and merge must pass. Web deployment remains explicit/manual. Original Draft source PR #118/#119/#120 are not implicitly merged.

# World Days

## Wave20 — complete 100-ID source-researched IT/EN cohort (13 November 2026)

- **100/100 distinct canonical IDs** (48 global, 52 national) have individually source-linked original IT+EN historical narratives in `data/editorial/batches/origin_stories_wave20_20261113.json`. All 100 manifest entries are reconciled; **0/100** remains without a draft history.
- Their dates, formal institution years versus earlier observances, promoters, date explanations or expressly unknown facts, and 2–5 contextual facts per language are described in the [100-story bilingual booklet](docs/WORLD_DAYS_ORIGIN_WAVE20_IT_EN_20261113.md) and the [100-ID source audit](docs/WORLD_DAYS_ORIGIN_WAVE20_SOURCE_AUDIT_20261113.md).
- **On the protected exact-head CI-positive merge only:** the historical research ledger increases from **225/1,111** to **325/1,111** unique canonical source-linked IT/EN histories; **786** origin histories remain unresearched at the unchanged 1,111-ID catalog size. Before merge `main` remains at **225**.
- These are **model-authored source-researched drafts, not qualified human factual or native language certification**. No six-locale human approval is claimed; `runtimeRichEditorialApproved=false` remains a fail-closed gate for public Rich Editorial.
- Wave20 source texts are preserved separately from 56 legacy reviewed editorial articles. No APK, Play Store, Pages deployment or rich runtime publication is authorized.


## Wave19: research the last seven gaps in the first 100 original bilingual drafts (12 November 2026)

This PR integrates **7 new unique canonical source-researched origin histories**: detained/missing UN staff, International Wellness Day, International Day of Greening the Planet, earthquake victims, Second World War remembrance (8–9 May), World Oceans Day (reused from original PR #99), and International Day of the Tropics.

- **After an exact-head successful merge:** source-researched IT/EN histories increase **218 → 225 / 1,111**, and individually unresearched origins decrease **893 → 886**. The original **100** index-only bilingual archival stories now each have a separate source-backed successor. This is a source-research milestone, not proof that all 1,111 are complete.
- The Tropics founding resolution is **A/RES/70/267**, not the incorrect **A/RES/71/279** (the latter establishes the MSME observance). The calendar generator and corrected source-index archive are now aligned.
- Five establishment years are added to canonical data with dedicated original primary-source URLs; the detained/missing staff day retains **null formal founding year** even though UN evidence confirms it has been marked since 1986. The new greening day and Tropics first annual observance remain unasserted where not individually documented.
- Original narratives and contextual facts in **EN and IT** are preserved with first-party evidence in `data/editorial/batches/origin_stories_wave19_20261112.json`, illustrated in a [new booklet](docs/WORLD_DAYS_ORIGIN_WAVE19_07_STORIES_IT_EN_20261112.md) with an [individual source audit](docs/WORLD_DAYS_ORIGIN_WAVE19_SOURCE_AUDIT_20261112.md).
- **No qualified human factual / native six-language certification is asserted.** The ES/FR/DE/PT texts in the oceans entry remain drafts; other new translations are pending. The Flutter offline origin-provenance bundle includes the research, but `runtimeRichEditorialApproved=false` keeps the user-facing rich history gated pending proper signoff.
- No APK, Play, Pages deployment, or editor auto-publishing.


## Completion of 155 pre-existing PR histories (2026-11-12)

This integration contains **79 unique IT/EN source-linked origin research histories**, preserving Wave17 (28) and Wave18 (51) separate booklets, individual institutional-source audits and validators. Together with already merged #108 (Nowruz 1), #109 (World Water Day 1), and consolidated #112 (Waves14–16: 74), these account for **all 155 already-prepared unique histories**. **After exact-head green merge:** individually sourced origins **218/1,111**, still requiring research **893**, and *zero* remaining source-linked histories in the tracked PR registry. No 6-language human editorial/native review is asserted; the research ledger is bundled as provenance only and the existing `runtimeRichEditorialApproved` flag continues to block display of unapproved rich history in Flutter. The prior 56 legacy reviewed editorials remain a separate metric. No APK, Play or deploy.


## Consolidated sourced origin research: 74 histories from Wave14–Wave16 (2026-11-12)

This PR integrates **74 distinct ID-bound historical records** from the existing Wave14 (16), Wave15 (32), and Wave16 (26) research branches; the canonical catalog remains **1,111 IDs**. **After passing CI and merge** the source-researched IT/EN origin count becomes **139**, with **972** to research and **79 prepared research drafts** remaining in PR #113 (28) and #114 (51). No new six-locale human-reviewed Rich Editorial publication is claimed; the fail-closed `runtimeRichEditorialApproved` check remains `false` for this research layer. The individual booklet, institutional source audit, and Python validator files are preserved separately per wave. The originating PRs #110 and #111 are superseded only after the consolidated merge succeeds. No APK, Play or deployment.


## Existing story registration — source research is not editorial publication (12 November 2026)

- **Current Wave13 checkpoint:** World Water Day added by PR #109 with UN General Assembly A/RES/47/193 (1992), first 22 March 1993. After validated merge **65/1,111** origin-researched in IT/EN; **1,046** still need research; **153** draft stories remain across PR #110–114. This does not constitute human-approved six-language rich editorial.

- **Current Wave12 checkpoint:** 64/1,111 source-linked IT/EN origins after PR #108 (Nowruz recognition 2010); 1,047 pending. UNESCO's older intangible heritage recognition and the millennia-old cultural tradition are not the same as this UN declaration. The 154 remaining draft histories in PR #109–114 remain unapproved in the six languages.

- **Current Wave11 integration checkpoint:** PR #107 adds World Day for Glaciers (UN adoption 2022; first annual commemoration on 21 March 2025), yielding **63/1,111 source-linked IT/EN origins** and **1,048 remaining** after CI and merge. No unsupported claim that Nowruz explains the UN's choice of date. The precise reason for choosing 19 March remains unverified. The 2022/2023 first annual observances are supported by separate original UN accounts. Formal proclamation is 2022 and first annual observance 2023; the specific reason for choosing 5 March remains unverified. This does **not** mean six-language human approval. The original historical origin is not asserted where the institutional sources do not establish it.
- **153 additional unique IT/EN story drafts** remain in PRs #110–#114; the machine registry is updated to exclude the merged Wave07 PR, and the validator checks that pending IDs are disjoint from origins already integrated.



- **Main before Wave07:** 57 individually source-linked origin histories in IT/EN out of 1,111 canonical IDs (55 at PR #101 plus 2 new seagrass/wildlife articles). The legacy **56 reviewed editorial articles** are a separate content layer.
- **153 remaining existing draft articles** are registered by unique canonical ID and originating PR in [the machine-readable pending-story registry](data/editorial/registry/pending_origin_story_prs_20261112.json), covering PRs #110–#114 (5 PRs); the registry does not merge the drafts or inflate the source-researched total. PR #102 is merged and excluded from the pending count.
- English and Italian research prose is NOT qualified human factual approval, and ES/FR/DE/PT have not received native-language signoff. The registry records no six-locale approvals.
- In keeping with `docs/PRODUCT_BIBLE.txt` §§16–18, the generated origin research ledger is retained for research/traceability, but its stories are **not automatically published as rich editorial**. `runtimeRichEditorialApproved` fails closed until a separate evidenced six-locale/human review mechanism is authorized. The Flutter detail panel retains the honest pending-history fallback.
- Existing source-linked drafts with open code-review findings (notably #104, #111, #112 and #114) remain pending. A passing automated CI is not a factual or native-language editorial signoff. No APK or Play Store release. **Operational caveat:** merging PR #102 automatically triggered the pre-existing GitHub Pages Web Preview deploy workflow (run 43277603486, successful); this PR changes `.github/workflows/deploy-pages.yml` to manual `workflow_dispatch` only to prevent further unattended deploys.


## First nine of the 100 original bilingual drafts — individual origin/source review (12 November 2026)

The existing 100 original Italian/English narrative drafts are now being reviewed **one observance at a time** against individual original institutions and resolutions. Nine of the 100 have been rewritten as source-grounded historical origin articles in `data/editorial/batches/origin_stories_wave05_20261112.json`, available to the app's offline origin-review ledger, including founding/first-observance year distinctions, the reason for the day where documented, the adopting authority and original proposer only when supported, and four contextual facts per story. They cover Logic Day, African/Afrodescendant culture, peaceful coexistence, human fraternity, pulses, Arabian leopard, women and girls in science, prevention of violent extremism and tourism resilience. Read the [per-day evidence register](docs/EDITORIAL_FIRST_NINE_OF_100_FACT_REVIEW_20261112.md).

**Source correction:** UNESCO World Logic Day is **40 C/Resolution 38**, not 39. The canonical `tool/build_dataset.py`, 100-draft archive, and readable booklet were corrected together, and a fail-closed validator protects against regressions. The complete historical 100-draft archive remains available without automatically promoting its 91 remaining original histories. **Expected after checks:** 55 origin-researched IT/EN articles out of 1,111, 1,056 still to individually research; all 100 original narrative drafts remain archived, nine with source-reviewed successor histories and 91 pending. This is not qualified human editorial/translation certification, nor is any ES/FR/DE/PT translation promoted. No APK/Play/deploy.

## 100 additional original IT/EN story drafts — source-index gated (12 November 2026)

The file [100 original bilingual draft stories](docs/WORLD_DAYS_100_ORIGINAL_STORIES_DRAFT_20261112.md) contains **100 distinct topic-specific narratives in Italian and English** (200 narrative versions), each linked to the canonical United Nations or UNESCO institutional calendar and the exact resolution identifier recorded by `tool/build_dataset.py`. The structured archive is `data/editorial/candidates/origin_100_original_bilingual_drafts_20261112.json`; `tool/validate_origin_100_original_drafts_20261112.py` checks exact identity, canonical dates, resolution IDs, links, original story presence, anti-duplication and fail-closed draft status.

**Important evidence boundary:** This is **100 written draft stories**, NOT 100 individually verified institutional origin histories or 100 new approved app detail panels. A general UN/UNESCO calendar listing is not enough to certify founding year, original proposer or the precise historical reason for a chosen date. Those fields are intentionally `null` until the original resolutions and other institutional pages are individually reviewed. Human factual review and ES/FR/DE/PT translation/review are still outstanding. The batch is deliberately stored outside `data/editorial/batches/origin_stories_wave*.json` so it does **not** turn draft text into a falsely source-checked runtime article. The previously verified IT/EN origin layer remains **46 of 1,111**; **1,065** still require specific historical certification, of which 100 now have dedicated new bilingual drafts. No APK, Play Store or production deployment.

## Origin Wave04: fourteen source-grounded UN / UNESCO histories (12 November 2026)

The offline origin-review ledger now consumes an additional **14 original IT/EN historical articles** derived from the already researched `un_primary_2026_11_03_02.json` institutional source pack: mother languages, happiness, autism, families, youth, democracy, older persons, disability rights, volunteering, anti-corruption, literacy, refugees, peace, and human rights. The new append-only batch `data/editorial/batches/origin_stories_wave04_20261112.json` records the documented adopting authority (and identified proposer only when supported), the distinct commemorated historical event versus establishment, two historically grounded contextual facts and exact first-party institutional links. The `tool/validate_editorial_origin_wave04_20261112.py` gate ensures the initial origin/date research and 14 established years match the canonical dataset, all 14 IDs are unique and previous original IT/EN research is preserved. The earlier six-locale editorial source remains in the *candidate* layer: ES/FR/DE/PT **have not been independently linguistically reviewed** and the user-facing detailed origin panel retains its explicit English fallback for them.

**At current 1,111-ID catalog:** 32 previously researched origins + 14 in Wave04 = **46** with source-grounded origin narratives in IT/EN; **1,065** require individual origin research (11 blocks: ten of 100 plus 65). **79** institutional establishment years already surfaced in the catalog are unchanged (these 14 were among the 79). The previous 56 runtime rich-editorial entries are not equated with 56 additional individually recertified origins. No APK, production web deployment or store release.

## Fifteen UN/UNESCO historical origin articles added to offline day details (12 November 2026)

Wave03 reuses and enriches fifteen **already source-researched** IT/EN narratives from the existing `un_primary_2026_11_03_03.json` batch. The new append-only origin file `data/editorial/batches/origin_stories_wave03_20261112.json` makes the articles available to the offline origin-review ledger and detail cards, with explicit adopting institutions versus independently documented proposers, date context, two source-related facts, and official links. Included: Holocaust remembrance, clean energy, interfaith harmony, radio, social justice, forests, racial discrimination, poetry, Down syndrome, zero waste, sport for development, books and copyright, press freedom, bees and jazz. Validation ties all 15 to the prior source record and the canonical establishment year without relabeling old drafts as six-language reviewed articles. On unchanged catalog 1,111, 17 existing researched origin histories + 15 Wave03 = **32 individually documented origin stories**, leaving **1,079** without this specific historical layer (11 work batches, ten of 100 plus 79). Existing 56 runtime rich-editorial entries are a **separate** count. ES/FR/DE/PT and qualified editor review are pending. No APK, production deploy or release.

## Eight new source-grounded World Days origin stories — 12 November 2026

Wave02 adds **eight original, individually source-researched IT/EN histories** for World Wetlands Day, International Day of Light, World Bicycle Day, International Day of Yoga, World Food Safety Day, World No Tobacco Day, World Population Day and World Teachers' Day. Source links are tied to UN, UNESCO, WHO, Ramsar and original governmental proposals. Origins distinguish commemorated events and the first celebrations from later institutional proclamations; uncertain founders or date symbolism remain explicitly unknown. The new append-only batch is `data/editorial/batches/origin_stories_wave02_20261112.json`, validated by `tool/validate_editorial_origin_wave02_20261112.py`. The builder automatically adds it to the offline 1,111-ID history ledger and updates the 100-ID research queues. This raises the **origin-researched total from 9 to 17** on an unchanged 1,111-ID catalog and reduces independent origin research pending from 1,102 to **1,094**. Do not conflate this source-research milestone with approval of ES/FR/DE/PT translations, human editorial sign-off or public production deployment. The 56 legacy rich-editorial articles are counted separately.

## Five UNESCO origin histories — 12 November 2026

The source-linked history ledger now draws from append-only editorial origin files: the original four-story batch plus `data/editorial/batches/origin_stories_wave01_20261112.json` with five additional original IT/EN narratives. Topics: illicit trafficking in cultural property, Islamic art, mathematics, women in multilateralism, and sustainable engineering. Each is linked to individually identified UNESCO/IMU first-party pages, with unknown founders/date rationales explicitly left unattributed. The generated origin history coverage and all 100-ID work batches re-evaluate the IDs so researched items leave the backlog. On a stable 1,111-record dataset this increases primary-source researched origins from 4 to 9, with 1,102 outstanding. ES/FR/DE/PT translations and independent editorial approval remain pending; no production release is implied.

## 100-at-a-time historical stories — full coverage queue

On the 1,111-observance checkpoint, four individually researched origin stories leave **1,107 histories pending origin-specific verification**. The source-aware worklist is now partitioned deterministically into 12 batches (eleven of 100 IDs, last of 7), retaining all canonical IDs and the first 100 research dossiers already introduced by PR #93. Legacy reviewed editorial articles and existing candidate drafts are preserved as separate review states, not auto-certified. Sources in the catalog are starting leads, not proof of a story's historic facts. See [100-batch editorial protocol](docs/EDITORIAL_ORIGIN_100_BATCHES_UNTIL_COMPLETE_20261112.md); CI produces `reports/editorial_origin_completion/` with one JSON per batch and a fail-closed coverage validator. **This prepares all batches; it does not assert that 1,107 new stories have been written.** Additional eligible observances remain welcome beyond 1,111.

## Published origin-research layer — four source-grounded IT/EN stories (11 November 2026)

This update adds an offline, consumer-visible **per-observance history card** for **4 of 1,111** World Days identities: [World Braille Day](https://www.un.org/en/node/49533), [International Day of Education](https://digitallibrary.un.org/record/1655099?ln=en), [World Environment Day](https://www.un.org/en/observances/environment-day/background), and Ireland's [St Brigid public holiday](https://www.workplacerelations.ie/en/what_you_should_know/public-holidays/). Original editorial prose is supplied in Italian and English, distinguishing how each date arose, the adopting institution versus an independently documented proposer, its purpose, and sourced contextual facts. Other locales display transparently labelled English fallback. The 1,111-row `origin_review_index.json` keeps all other histories explicitly pending rather than presenting metadata as reviewed prose; 56 legacy editorial entries remain separate. Generated by `tool/build_origin_review_index.py` from first-party sources and validated via CI, including signed build paths. The catalog identity total is unchanged.


## Ireland February public-holiday source correction (2026-11-11)

The 1 February *traditional cultural* Saint Brigid observation and the *statutory public holiday* are distinct canonical records. The statutory holiday began in 2023, and the Irish [Workplace Relations Commission](https://www.workplacerelations.ie/en/what_you_should_know/public-holidays/) specifies the first Monday of February except when 1 February is a Friday, in which case Friday 1 February is the holiday. The record now has reviewed source-derived annual date overrides for 2023–2100; the app fails closed beyond that validated horizon. Flutter and Python tests cover the 2026/2027/2028/2029/2030 transitions. English source-backed origin summaries for the two related records are staged for human editorial review in `data/editorial/candidates/irish_brigid_two_stories_primary_20261111.json`; these are not falsely promoted as approved rich articles. The catalog remains 1,111 IDs; this patch corrects dating and primary-source provenance, not identity count. A full all-record cultural and statutory audit is outstanding.


## Wave10 — 100 national institutional-calendar additions (PR pending)

The next exact 100-record source batch adds **50 commemorative days** listed by South Korea's Ministry of the Interior and Safety and **50 artist/cultural anniversaries and remembrance dates** indexed by the Philippine National Commission for Culture and the Arts. Proposed catalog: **611 → 711 unique canonical identities** (**289 global + 422 national**) with 36 country choices unchanged.

Authority: [Korean Ministry of the Interior and Safety official commemorations](https://www.mois.go.kr/chd/sub/a05/feteDay/screen.do); [Philippine National Commission for Culture and the Arts official significant-date index](https://ncca.gov.ph/events-calendar/monthly-observances-and-significant-dates/). **Philippine artist birthday/death anniversaries are cultural calendar dates, NOT new legally designated public holidays.** Source status, Korean original titles, recurrence rules and source-classification boundaries are retained in the batch; NCCA's live page may deny automated access, so its web-index extract needs direct-page verification before final editorial certification.

Six localization keys are present, but EN fallback in IT/ES/FR/DE/PT is flagged `ENGLISH_FALLBACK_NATIVE_REVIEW_PENDING` for all 100. `introducedYear` remains absent unless separately established. The new 100 are `editorialStatus=STUB`, preserving the 56 existing source-reviewed long-form narratives. This is a catalog-only PR with no APK/signing/device/Play activity.


## Wave09 — 73 national observances; 100 new canonical records across Wave08 + Wave09 (PR pending)

This proposal adds **73 primary-institutional national calendar identities** in **Slovakia (23), Czechia (18), Poland (13), Sweden (9), Norway (5), Finland (5)**. Existing source-approved Wave08 contributes **27 new Canadian identities**. After a green CI and merge, these two waves together will have introduced **100 new canonical records** from the 511-record baseline, resulting in **611** (**289 global + 322 national**) with **36 markets** unchanged.

Direct source authorities: [Slovak Government memorial-days law summary](https://www.vlada.gov.sk/slovensko/statne-sviatky/), [Czech Ministry legal text 245/2000](https://ppropo.mpsv.cz/zakon_245_2000), [Polish Culture Ministry official state-flag schedule](https://www.gov.pl/web/kultura/obowiazek-wywieszania-flagi-panstwowej-rp), [Swedish Riksdag flag-day regulation](https://www.riksdagen.se/sv/dokument-och-lagar/dokument/svensk-forfattningssamling/forordning-1982270-om-allmanna-flaggdagar_sfs-1982-270/), [Norwegian Government state flag regulations](https://www.regjeringen.no/no/dep/ud/dep/diplomatiske-forbindelser-og-protokoll/norges-flagg-forskrift/id449230/), [University of Helsinki Almanac Office 2026](https://almanakka.helsinki.fi/en/flag-days-and-holidays/flag-days-in-2026).

**Localization debt disclosed:** EN titles are currently intentional fallback texts in IT/ES/FR/DE/PT for the 73 Wave09 additions. UI works in six locales, but these **73 localized title translations have not yet been prepared or certified**. The new 73 remain `editorialStatus=STUB`, all founding years are unknown until independently supported, and the existing **56 reviewed long-form stories** are unchanged. No APK, Android signing, device, Play or production release.


## Canadian Heritage Wave08 — 27 national commemorations (PR pending)

A Canadian Government institutional-calendar batch proposes 27 additional Canadian civic/remembrance entries in the offline source generator, with six display-title locales and review-gated source metadata. Proposed catalog **538 unique = 289 global + 249 national**, with Canada increasing **5 → 32** records. No new country option, billing, APK, device or Play publishing. All 27 entries remain rich-editorial STUB without fabricated establishment years.

Originating index: https://www.canada.ca/en/canadian-heritage/services/important-commemorative-days.html . This includes national and recognized community observances, not necessarily statutory public holidays; do not conflate jurisdictional significance with holiday entitlement. Source-specific establishment acts and native-locale editorial approval are distinct future gates. Reviewed long-form narratives remain **56**. Do not claim these new records are on main until the protected CI and PR merge succeed.


## Wave07 — 32 documented national days across five additional markets (PR pending)

The proposed source pack `2026.11.10.3` adds **32 canonical national observances** in **Estonia (17), Latvia (5), Lithuania (6), Iceland (3), Luxembourg (1)**. Distinct source-level identities grow **479 → 511**, with **289 global + 222 national** records, **36 country choices**, and English plus IT/ES/FR/DE/PT display titles. Previous IDs, favorite identity and calendar visuals remain untouched. **This is a PR proposal until reviewed, validated and merged**.

Primary sources: [Estonia national and flag days](https://www.eesti.ee/en/artikkel/republic-of-estonia/republic-of-estonia/national-public-and-school-holidays); [Latvian Ministry of Foreign Affairs](https://www.mfa.gov.lv/en/latvian-national-holidays); [Lithuanian Seimas labour code, Article 123](https://e-seimas.lrs.lt/portal/legalActPrint/lt?actualEditionId=bappumbxwA&category=TAD&documentId=10c6bfd07bd511e6a0f68fd135e6f40c&jfwid=-zl0c8j43x); [Central Bank of Iceland 2026](https://cb.is/about-the-bank/public-holidays-in-iceland); [Luxembourg Labour Inspectorate](https://itm.public.lu/en/conditions-travail/conges/jours-feries.html).

Unknown first-established years remain `null`, not guesses. Rich editorial remains **56 reviewed**, all new 32 entries `STUB`, **430 still NOT_RESEARCHED_LONG_FORM**, **70 supported introduced years**, **441 unknown**. Localized display titles are implementation drafts, not professional native-linguistic certifications. No APK, signing, Android physical QA, Play Store or release actions authorized.


## Wave06 primary-national catalog — 16 source-backed observances in 3 new markets (PR pending)

Wave06 proposal adds **16 fixed-date national observances** across **Malta (8), Croatia (4) and Cyprus (4)**, sourced from government or competent public-authority 2026 holiday calendars. Proposed catalog **479 canonical identities = 289 global + 190 national**, with **31 market choices** and complete six-language display-title coverage. Original 463 IDs remain stable. The seven UNESCO/WHO additions in PR #76 have been merged; this change is **not yet merged**.

The 16 Wave06 entries have `editorialStatus=STUB` and no fabricated introduction years. Existing **56 source-reviewed rich histories** remain unchanged. The tally of sourced introduction years stays **70**, with **409 unknown** (displaying `*`). **398 catalog entries are still classified NOT_RESEARCHED_LONG_FORM**, excluding separate candidate stages. Translations require qualified linguistic acceptance before asserting editorial approval. No APK, signing, native device certification, billing or Play release.

[Source batch](data/market/wave06_primary_mt_hr_cy_20261110.json) · [dedicated validator](tool/market_wave06.py) · [generated catalog gate](tool/validate_wave06_generated.py).


## Institutional Wave05 — seven global admissions (10 November 2026, PR pending)

Candidate version `2026.11.10.1` adds **7 institutionally documented global records** (UNESCO ×6, WHO ×1) to the deterministic catalog: **463 distinct records** = **289 global + 174 national**. Existing IDs are retained, and all seven title translations are supplied in EN/IT/ES/FR/DE/PT. Exactly **five** new establishment-year fields are supported by originator documentation; two are intentionally left unknown. Source-reviewed **Rich Editorial remains 56**, with **382 records** lacking approved long-form stories; 70 introduction years have documented sources and the remaining 393 display `*`. All seven new entries remain editorial **STUB**; translated display titles are pending native-language certification.

This is **source-code PR state only** until exact-head CI and merge. The Wave04 section below is a historical baseline. Owner pause on APK/signing/Android physical QA/Play release stays in force.


## Content-first Wave04 — 456 distinct observances, 28 countries (9 November 2026)

[Wave04 source and methodology](docs/CATALOG_WAVE04_15_COUNTRIES_2026-11-09.md). The offline catalog is expanded from 373 to **456 canonical identities**: **282 global** entries preserved and **174 national/institutionally recognized** entries (+83). The country selector grows from 13 to **28 countries**, adding Czechia, Slovakia, Norway, Finland, Sweden, Poland, Ireland, Netherlands, South Africa, Philippines, New Zealand, Singapore, South Korea, Argentina and Peru. New titles are localized for EN/IT/ES/FR/DE/PT, and fixed/movable recurrence rules are source-gated.

**Truth and editorial distinction:** 56 Rich Editorial stories currently REVIEWED and shipped; 25 complete six-locale candidate drafts remain **PENDING qualified human/source review**, not runtime approved; 375 records still lack researched in-depth narratives. 65 introduced years are source-supported, unknown 391 show `*`. The new metadata records are not misrepresented as 83 approved histories. The Finnish Almanac customary flag days are *institutionally recognized*, not government-established statutory holidays.

Content revision **2026.11.09.4**, original 373 IDs and user preferences preserved. The 1,000+ unique-date ambition remains **open (544+ new sourced records still required)**.

**Owner pause:** APK creation/signing, Android physical certification, Play Billing and Google Play release all remain SUSPENDED. Only source Flutter CI and Web Preview may run. Old figures farther down this README remain historical snapshots, not the latest source truth.

## Content Wave03 — 13 countries, 373 verified-identity observances (9 November 2026)

Source candidate built by [World Days Country Wave03](docs/COUNTRY_WAVE03_SIX_NEW_MARKETS_2026-11-09.md): **373 canonical observances** = **282 GLOBAL + 91 NATIONAL**, adding 19 primary-source country records beyond the previous 354. Six additional selectable countries **Canada, Australia, Brazil, Mexico, India and Japan** bring the total to **13** countries. Their names and all record titles are available across EN/IT/ES/FR/DE/PT. National observances and shared global days remain separate in country browsing. Content version **2026.11.09.3**.

- 64 introduction years with explicit official evidence; 309 unknown founding years render as `*`. Workday substitute holidays are NOT treated as new commemorative dates.
- **56 Rich Editorial articles REVIEWED and shipped**; **25 stories now have six-language candidate texts** (150 editions: 8 Wave04, 9 Country Wave01, 8 Country Wave02). These are AI-assisted drafts requiring **qualified human factual and linguistic review**, not runtime-approved articles. Remaining **292** canonical IDs lack researched long-form narratives. [Exact editorial matrix](docs/EDITORIAL_25_SIX_LOCALE_DRAFT_QA_2026-11-09.md).
- The Wave03 dataset and 25-story completeness are validated in CI, with inspectable country/year/review-state artifacts. Existing 354 IDs, offline fallback and user preferences are preserved.
- **APK/signing, physical Android certification and Google Play publication remain ON HOLD** under the current product decision. Web source QA and Web Preview are allowed. Do not infer a signed mobile release from green Flutter CI.

Older counters below this heading are past snapshots and do not override this source state.

## Content-first update — Wave02, 9 November 2026

The catalog now builds **354 distinct source-linked observances** (282 GLOBAL + **72 NATIONAL**) following a second wave of **15** national/civic dates: Spain +4 (total 8), Germany +2 (total 4), Portugal +5 (total 9), United Kingdom +4 (total 8). Italy 25, France 9 and United States 9 remain unchanged. Each new entry has official institutional provenance, a correct fixed recurrence and unique titles in **EN/IT/ES/FR/DE/PT**.

- Content revision **2026.11.09.2**; original 339 IDs untouched. Country browsing keeps separate international and national sections.
- **56 REVIEWED** historical articles in the runtime. Another **25 are DRAFT only**: Wave04 8 (six locales), Country Wave01 9 (EN/IT) and Country Wave02 8 (EN/IT). **273** records still lack researched long-form histories; their source-overview remains available.
- **51** formal establishment years have a source; unknown years remain *.
- [Wave02 complete source-by-source ledger and history status](docs/CATALOG_GROWTH_COUNTRY_WAVE02_2026-11-09.md). Human historical and translation approval is required before publishing drafts.
- **APK production, signing, Android certification and Google Play are ON HOLD** by user decision; the new Flutter source/CI checks are allowed. This source update does not certify hardware or Store behavior.

Earlier content totals further down this README describe historical phases, not the latest main.

## Country catalog expansion — 9 November 2026

**Source feature:** [World Days catalog growth and history program](docs/CATALOG_GROWTH_COUNTRY_STORIES_2026-11-09.md). Source-only development, **APK and Google Play / Android certification currently ON HOLD by user request**.

- Offline canonical seed now builds **339 distinct observances (282 GLOBAL + 57 NATIONAL)**, adding 43 government-backed national/civic dates to the previous 296 without changing existing IDs or saved preferences. Seven markets: IT 25, ES 4, FR 9, DE 2, PT 4, GB 4, US 9. National and international sections are deliberately distinct.
- The new country discovery screen offers **All / National / Global** filters with counts and lazy list construction (no eager 300-card widget tree). Dates include fixed and nth/last-weekday rules; official documentation backs each new record and six-locale titles. Country overview content remains useful offline.
- Rich Editorial reviewed **56/339**. There are 8 six-language Wave04 draft stories plus 9 new EN/IT country-history drafts pending editorial and translation approval; **266** are still without a researched full narrative. Verified formal founding years = **41/339**; unknowns display *.
- The app's previous verified previews, ad settings, favorites, reminders, billing and existing remote-pack semantics are retained; content revision **2026.11.09.1** is monotonic. These changes are **not** proof of Android device behavior or publication readiness.

Older counters in this README are historical snapshots; use this section and the live sources/tests for the current state.

## Verified source status — 9 November 2026

The [five-maxi-step Audit 360](docs/AUDIT_2026-11-09_FIVE_MAXISTEPS_360.md) separates implemented source and CI evidence from physical device, Play Store and editorial review.

- The canonical catalog includes **296 observances** with offline six-locale title/overview support.
- **56/296 Rich Editorial articles** are already reviewed across EN/IT/ES/FR/DE/PT. Eight additional historical narratives in six locales were authored as **draft editorial candidates only** ([Wave04 review gate](docs/EDITORIAL_WAVE04_CANDIDATES_2026-11-09.md)); **232 records** still lack a researched full story. Source-proven introduction years remain **35/296**; proposed new years are not published.
- The around-the-world 390px layout issue #52 is fixed. Saved 296-favorite widget test is green in CI, but actual Android scrolling FPS/jank and RAM remain **NOT MEASURED**. The physical profile instrumentation is in [#54 runbook](docs/SAVED_ANDROID_PROFILE_RUNBOOK_2026-11-09.md).
- Production Release remains **BLOCKED** by [#43](https://github.com/riccardopinato/World-Days/issues/43) until Play Billing sandbox, owner controls, signed exact-source APK/AAB, notifications/widget on a physical phone and Play/AdMob declarations are documented. The source ARM64 build is not production signing.

Historical numbers and dates farther down this README describe older phases and must not override the statuses in this section.

**Discover what the world observes today.**

World Days is an English-first, multilingual Flutter consumer app for international and world observances. V1 production scope is Android-first with a Flutter Web Preview; iOS production release is post-v1. The product keeps canonical verified observances separate from editorial/discovery candidates and preserves provenance for every record.


### Localized observance titles
World Days keeps stable canonical observance IDs while displaying all 296 current titles in English, Italian, Spanish, French, German and Portuguese. The title packs are static and bundled at build time, so language switching and search stay fully offline. Search accepts both localized and canonical English titles.

## Delivery status — 3 November 2026

The scoped stabilization changes from
[PR #44](https://github.com/riccardopinato/World-Days/pull/44)
are merged on protected `main`. Automated Flutter tests, timezone
regressions and Web/Android build checks are distinct from production
release certification.

**World Days is NOT yet published/certified.** The next external
release gates are tracked in
[issue #43](https://github.com/riccardopinato/World-Days/issues/43):
a Play-installed test AAB, one-time Remove Ads purchase/restore,
exact-source signed artifact, real Android notification/widget tests,
AdMob verification and Play Data Safety/Store metadata. A release
must not be tagged until these are recorded against the identical
source/artifact hashes.

## Current implementation

The foundation references App Factory baseline `47c47f49a7b46812e3bd6f1231c3524f2b52b826` (Master v26.6 / Golden Index v18). The Golden v28 CivilDate reference was integrated as a scoped, byte-identical vendored source pilot in PR #38; this is **not** a full migration of every app subsystem to Factory v28.

Implemented in this first real repository pass:
- bundled canonical catalog and 2026 occurrence index;
- semantic category taxonomy independent from visual artwork keys;
- deterministic recurrence engine;
- Today, Calendar, Discover, Saved and Settings navigation;
- observance detail/source transparency;
- local favorites, recents, streak and profile preferences;
- EN/IT/ES/FR/DE/PT UI localization plus 296/296 localized Verified Overviews and reviewed rich editorial locale packs;
- responsive Material 3 theme;
- lightweight visual-key artwork across Today, cards and detail;
- themed Discover collections and locally generated share cards;
- configurable local reminders with notification diagnostics: the daily reminder is one continuous generic notification at the selected local time (no tailored 21-day horizon); tapping opens the current Today page. Weekly/favorite/category plans are unchanged. Native delivery, timing and tap behavior still require exact-artifact physical validation; `OWNER_RELEASE_HOLD` remains in force;
- Android Today Home Screen Widget backed by a 45-day offline projection;
- deterministic notification/widget deep links;
- branded World Days launcher icon;
- UMP-gated top adaptive AdMob banner with separate QA/test and production lanes; inline/interstitial ads are outside v1;
- public production privacy policy hosted with the Web Preview;
- permanent Android release identity with verified production APK/AAB signer continuity;
- provider-agnostic lifetime Remove Ads entitlement core plus official Flutter store-billing adapter;
- source-bound signed Android workflows: pubspec versionName/versionCode plus machine-readable source/signer/APK/AAB identity manifests;
- verified Remote Content Pack v1 with HTTPS manifest, SHA-256 gate, staged activation, rollback and immutable bundled fallback;
- dataset, recurrence, retention, entitlement and remote-content failure/rollback tests;
- GitHub Actions for real Flutter analyze/test/Web/Android validation with explicit dependency resolution and a fail-on-lock-drift gate.

Production UMP consent, Privacy Choices, banner serving and permanent Android signing have prior physical/CI validation. V1 has no separate first-party analytics SDK/event pipeline. Remove Ads code paths include non-consumable purchase, restore, pending/cancel/error handling, durable provider-finalization recovery and ad-request suppression; the Play one-time product and sandbox evidence remain open. Remote Content Pack v1 + G.1 hardening are implemented with bundled fallback, pinned GitHub Pages origin, hard-capped streamed downloads, staged rollback and hosted checksum smoke validation. Native notifications/widget still require exact-artifact physical-device acceptance. Verified Overview coverage is 296/296 in EN/IT/ES/FR/DE/PT; Rich Editorial remains a separate curated layer at 28/296 reviewed records. The post-Phase-G audit reopens exact-artifact certification for the current main SHA; see `docs/AUDIT_2026-10-15_POST_PHASE_G.md` and `ROADMAP.md`.

## Privacy

Canonical public Privacy Policy:

https://riccardopinato.github.io/World-Days/privacy.html

## Bootstrap

The repository can generate missing standard Flutter platform scaffolding deterministically:

```bash
python3 tool/build_dataset.py
./tool/bootstrap_platforms.sh
flutter pub get
flutter gen-l10n
flutter analyze
flutter test
flutter run
```

Web preview:

```bash
flutter build web --release --base-href "/World-Days/"
```

## Data

- `assets/data/official_core.json`: canonical verified/institutional seed.
- `assets/data/occurrences_2026.json`: generated full-year occurrence index.
- Discovery-source ingestion is a later content PR; the first CI baseline uses only the canonical generated catalog.

A discovery listing is never promoted to an official badge merely because an editorial calendar lists it.


## Visual content

Step 8 uses a deterministic first-party procedural illustration system as the guaranteed offline visual layer. The same visual keys drive Today/detail heroes, observance cards, Discover collections and generated 4:5 share cards.

Third-party photography is optional and cannot ship without creator, source, license, attribution and checksum metadata. See `docs/VISUAL_CONTENT_POLICY.md`.


## Remote content updates

Mobile builds can consume a versioned World Days catalog pack from GitHub Pages.
The app pins payloads to the approved GitHub Pages content origin, streams them
through the manifest byte cap, and verifies expected byte size, SHA-256 and the
full catalog domain contract before switching the active pack. Activation keeps
a previous verified version for rollback; if remote content is unavailable or
invalid, bundled assets remain usable. Web intentionally stays bundled-only.

See `docs/REMOTE_CONTENT_PACK.md`.


## Release governance

Release identity and evidence conventions are defined in `docs/RELEASE_GOVERNANCE.md`. Privacy/Data Safety engineering inputs are frozen in `docs/DATA_SAFETY_INPUTS.md`.

Production Android builds are accepted only from `main` and derive `versionName` / `versionCode` from the committed `pubspec.yaml`. Signed QA uses the same source-controlled version identity instead of the workflow run number. Both signed lanes emit an exact-artifact manifest binding source SHA, workflow run, signer and APK/AAB hashes; see `docs/PHASE_FJ_RELEASE_PREP_EVIDENCE.md`. GitHub branch-protection administration remains a repository-owner gate because the connected GitHub integration does not have Admin permission.


## Template Notion — riferimenti

[Catalogo Template Notion](docs/TEMPLATE_NOTION/README.md): ricerca su modelli potenzialmente adattabili a World Days, nessuna importazione o funzionalità attivata.


Fast Track IA 3.0: after the original 947 catalog, two admitted UNESCO
observances and a separate five-source WHO/UNESCO pilot yield 954 source-bound
canonical records in the generated content pack, subject to exact-head CI.
The product remains offline-first; no auto Store/Web release. See
`docs/FASTTRACK3_INSTITUTIONAL_FIVE_RUNTIME_IMPORT_20261201.md`.
