# World Days — approved gold-standard story template (December 1, 2026)

**User-approved reference:** five screenshots of the Italian detail page for
**International Day of Sport for Development and Peace**
(`international-day-of-sport-for-development-and-peace`), provided in the chat.
The screenshots are reference material only; no user's image is copied into the app.
The screenshots exhibit historical research and six-locale editorial content
as separate factual/editorial layers.

## Binding product decision (all public observances)

Apply the same **order and visual structure** to every public World Days detail:

1. Color-category hero: localized observance title, officiality, responsible
   authority; share and favorite actions.
2. **In breve / At a glance:** source-verified date or period, establishment
   year when proven (otherwise `*`), named authority, resolution when present,
   scope and verification date.
3. **Historical reconstruction card**, always visible, in the chosen UI locale:
   * How it began / Come è nata;
   * Who established it / Chi l'ha istituita;
   * Why it exists / Perché esiste;
   * Worth knowing / Da sapere, with individual, source-grounded bullet facts;
   * researched citations when the specific original history provides them.
4. **The story behind this day:** original source-backed editorial hook,
   understandable description, date rationale, origins, why it matters,
   verified facts where present, and annual campaign where available.
5. **How to participate:** only evidence-appropriate actions; no medical,
   political or legal claims from general templates.
6. **Related observances:** canonical ID-based local suggestions; an explicit
   no-results state where nothing is suitable, no fabricated links.
7. **Sources:** real canonical URLs with provenance, tier and verification date.

## Coverage does not equal historical completeness

The shared Flutter `UniversalOriginStoryCard` renders all four blocks for
every public day. This is a **presentation contract**, not an automatic claim
of 1001 individualized historical biographies. Distinguish:
- `primaryResearch` EN/IT source-history (where publication preview is
  permitted) from source-verified editorial history in EN/IT/ES/FR/DE/PT;
- authority listed in a record from **the actual founder**. Do not equate
  the two when founding provenance is missing;
- source URLs from proof of the particular historical reason or founding year;
- annual date vs anniversary or founding event; show `*` for unknown years;
- editorial contextual copy from independently reconstructed history;
- current locale copy vs visibly labeled EN fallback for EN/IT-only research.

All six UI locales have template labels and transparent pending notices.
No new app storage, endpoint, permissions, analytics, providers, AI paid APIs
or generated fake historical copy. Data edits only after individual primary
source review, QA and separate content-pack admission gate.

## Repeatable, noninflated source research plan

The CLI `tool/report_story_template_coverage.py` runs after content-pack
admission and emits:
- `reports/story_template_coverage.json` — public-ID, six-locale matrix
  for origin, founding entity, purpose, facts, original narrative, actions;
- `reports/story_template_research_waves.json` — exact public IDs still
  missing one or more facts, split into source-only research cohorts of up
  to 100 with canonical URLs and per-locale missing fields.

These are nonpublishing research queues. Existing 424 source-specific origins
and their six-locale copy are preserved; their source-specific founding role
still requires its own field-level evidence, not silent inference. The
first-party sponsor metadata isn't a substitute for verified founding history.

## Acceptance and rollout

- CI must build 1005 canonical / 1001 visible, check six-language ARB keys,
  run source-research audit tests, Flutter widget tests, Rome civil-date
  tests and Web build on the exact PR head.
- Physical screenshot check at 360/412/800dp, 200% text, dark mode and all
  six languages remains a separate acceptance gate.
- No Web Pages deploy, Android APK release, Play listing or billed AI job is
  automatically authorized by this source-and-template change.
