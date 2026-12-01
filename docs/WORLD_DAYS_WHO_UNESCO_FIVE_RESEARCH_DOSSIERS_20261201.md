# World Days — Five WHO/UNESCO candidate dossiers: source/date and 6-locale drafts

Research started: **2026-12-01**. Baseline `main@5843cc05b099fe76dbde87a9430c2dfc158f721a` (after PR #262). Source lead archive: [PR #260](https://github.com/riccardopinato/World-Days/pull/260) and read-only reconciliation `tool/reconcile_seven_institutional_sources.py`: **7 leads**, **2 existing canonical titles**, **5 unmatched titles**. This matching is a screening heuristic; it is **NOT** a certification that five new canonical identities are legally unique and eligible for publication.

## The five source-researched leads

| English title | Annual date | Originator primary page | Evidence scope |
| --- | --- | --- | --- |
| World Hand Hygiene Day | 5 May | [WHO campaign](https://www.who.int/campaigns/world-hand-hygiene-day) | WHO-led annual hand-hygiene campaign, launched 2009; no formal establishment year inferred for the observance |
| World Rabies Day | 28 September | [WHO campaign](https://www.who.int/campaigns/world-rabies-day) | WHO recognizes/supports the day; no claim that WHO Member States created it |
| World Polio Day | 24 October | [WHO Europe campaign](https://www.who.int/europe/campaigns/world-polio-day) | WHO regional campaign support; 2002 Europe polio-free certification is not an establishment year |
| World Leprosy Day | Last Sunday of January | [WHO campaign](https://www.who.int/campaigns/world-leprosy-day) | Annual movable observance, WHO support and stigma reduction; not a fixed 25 January |
| International Day against Violence and Bullying at School, including Cyberbullying | First Thursday of November | [UNESCO day](https://www.unesco.org/en/days/against-school-violence-and-bullying) and [2019 UNESCO proclamation](https://www.unesco.org/en/articles/new-international-day-against-violence-and-bullying-school-including-cyberbullying) | UNESCO Member States' 2019 proclamation and recurrence, distinct from annual edition |

The record JSON at `data/intake/fasttrack_institutional_five_source_verified_20261201.json` contains **5 distinct proposed identities**, authority-class conservatism (WHO campaigns = `RECOGNIZED_INSTITUTIONAL`, UNESCO proclamation = `OFFICIAL_UNESCO`), annual 2026–2028 date vectors, source URL, canonical English and translated titles **EN/IT/ES/FR/DE/PT**, and **30 short, original six-locale research draft narratives**. WHO days have `introducedYear: null` rather than false claims; UNESCO has `2019` with a separate source URL.

## Source and editorial guardrails

- This work preserves **all runtime catalog IDs, counts, date indexes, favorites, notifications, translations and content packs** unchanged. In particular **947 canonical base / 943 visible** remain the baseline unless another individually approved catalog PR changes it.
- `editorialDrafts` and `localizedTitles` are researched/AI-authored working copies, not certified translations, not app-facing files and not externally professionally reviewed. The deterministic donor checks structure/date/origin, **not historical factual truth or translation semantics**.
- A WHO campaign page can document annual observance and WHO support without proving that the World Health Assembly officially designated it. Preserve this distinction in downstream authority taxonomy and UI.
- Do not classify World Rabies Day as a biographical death-anniversary-only observance: it is a separate public-health day, even where an historical date association exists.
- Compare each candidate **against all canonical IDs and semantic aliases**, existing source pages, other international/local observances and 2026–2028 recurrence. Source host allowlisting is not independent page verification.
- Do not treat 5 source leads as 5 accepted public days, 5 imported rich histories or evidence that the catalog has reached 952. An exact-source, per-ID promotion process is still required. No account/provider/billing/mobile Store changes.

## Pipeline acceptance

`Dev checks` runs `tests/test_five_institutional_source_batch.py`, followed by the shared Fast Track runner on the five-row JSON. Expected research-only output: **5 research reviewable, 0 BLOCKED**, with `publicationAuthorized=false`, `humanCertified=false`, `runtimeChanged=false` and `sourceClaimsIndependentlyVerified=false`. A mismatch fails CI, never auto-promotes.

For future content admission: prepare a separate cumulative PR with exact canonical alias/dedup evidence, sources, provenance and language QA, decide whether WHO campaigns belong in the agreed World Days scope, update generated catalog-count contracts coherently, test 2026/2027/2028 and UI/Flutter/Web/Android. New **user-visible count** must be computed from the actual runtime after the four existing exclusions. To exceed **1,000 visible records** starting from 943, **at least 58 new visible identities** are required, not the previously stated 53-to-1,000 based on the 947 pre-exclusion base.

END WHO UNESCO FIVE RESEARCH DOSSIERS
