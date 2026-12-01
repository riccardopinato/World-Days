# Fast Track IA 3.0 — two independently admitted cohorts, seven new days

Date: 2026-12-01. World Days scope: generated/offline Flutter content only.
Factory baseline: App-Factory-Core@376a588608a3bbe32e01262c334e0ee9f6c5e50c.

After #267 integrated two UNESCO-proclaimed events, the canonical 947 legacy
identities become 949, with the original 947 IDs and historical 424/424
source-reviewed stories unchanged.

This second **five-source WHO/UNESCO cohort** uses an independent AI source
review ledger pinned to the original research archive Git blob. Its own
intake remains `publicationAuthorized:false`; only the separate ledger
permits source-checked admission:
- WHO World Hand Hygiene Day: 5 May; WHO campaign support, not Member-State
  legal designation
- WHO World Rabies Day: 28 September; public health, not merely a personal
  death anniversary
- WHO Europe World Polio Day: 24 October; not the 2002 Europe certification date
- WHO World Leprosy Day: last Sunday in January, not fixed 25 January
- UNESCO school violence/bullying/cyberbullying day: first Thursday November;
  2019 proclamation with original UNESCO source

Six locale original short contextual stories (EN IT ES FR DE PT) for all 5
identities were reviewed against the original primary WHO/UNESCO evidence.
No new model is invoked at import. Labels keep WHO as RECOGNIZED_INSTITUTIONAL
and UNESCO as OFFICIAL_UNESCO; no fabricated WHO establishment year.

Build-stage ordering is **strict**: first rebuild the full source-verified
legacy 947 baseline; then apply the two UNESCO records with
`tool/publish_admitted_institutional_delta.py` (949), then apply the five
WHO/UNESCO records with
`tool/fasttrack3_promote_institutional_five.py --publish` (954),
verify the final five-source ledger, and build+validate the 954 runtime
content pack. The five-source importer rejects partial prior imports and
drifted SHA or locale. A second `--verify` does no writes.

Expected before / after new five-source cohort:
- canonical: 949 -> **954**, visible 945 -> **950** (four exclusions)
- six locale editorial records: 949 -> 954 each
- independently admitted new canonical IDs: 5, multilingual narratives: **30**
- combined 2026-12-01 cohorts: **7 new IDs / 42 texts**
- resulting content pack version: **2026.12.01.2**
- signed Store release: **NOT authorized**
- public Pages deploy: **manual only**, no automatic publish
- physical Android acceptance: **not demonstrated by compilation alone**

CI must prove the final generated runtime receipt and the actual content pack,
plus Flutter tests, Web build and Android dependency-compile evidence on exact
PR head. No source draft or PR-only file counts as INTEGRATED_MAIN.
