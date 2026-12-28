# World Days — two new source-reconciled Gold histories in six languages

**Consumer:** World Days; **Factory baseline:** App-Factory-Core `44bdca48b0c27ee4692780ff666102dac2221b2b` (CURRENT master v27, Golden Index v31).

The user-approved International Day of Sport for Development and Peace continues to define the universal card. The present tranche adds **two genuinely corrected, source-linked six-locale historical origins**: International Asteroid Day and Global Day of Parents. They already had documented EN/IT histories; the original batches are left immutable. The new ES/FR/DE/PT translations replace faulty early Qwen drafts, and the Italian parents' founding-entity sentence is corrected.

### Institutional source checks

- UN International Asteroid Day: https://www.un.org/en/observances/asteroid-day — UN General Assembly **A/RES/71/90, 2016**, anniversary of Tunguska **30 June 1908**; proposal by Association of Space Explorers endorsed by **COPUOS**.
- UN Global Day of Parents: https://www.un.org/en/observances/parents-day — **1 June, established by General Assembly A/RES/66/292 in 2012**; follows UN Family Year **1994**. The resolution draft **A/66/L.59** came from the President of the Assembly; **the General Assembly itself** voted on the designation.
- The underlying source file `data/editorial/batches/origin_stories_wave15_20261112.json` is pinned by Git blob `49ea2693301cb13df6bd10493b3074b552f5a82f`. A changed original or altered four-digit year causes validation to FAIL. Other unvisited links are not declared live-reverified.

### Runtime

The source-research ledger includes the two reviewed translations in their selected language with the existing **AI source-linked, not independently human-certified** disclosure. **No Rich Editorial human approval**, new identities, canonical years, schedule changes, rights claims, stored user data or API dependencies. The source previews increase from 5 to **7** (not 1,001 detailed history certifications).

QA: Python checks for exact source Git hash, no duplicate IDs, matching founding-year/fact years across 4 locales and correct institution; Flutter renders all 8 new locale/id combinations at 360dp. Full CI/build gates still apply.

The 100-source Qwen review PR #275 remains separate and on HOLD; its 270 technical PASS translations are **not** bulk imported. This two-ID correction is an incremental public content update and cannot be misreported as a completed 100-story wave.
