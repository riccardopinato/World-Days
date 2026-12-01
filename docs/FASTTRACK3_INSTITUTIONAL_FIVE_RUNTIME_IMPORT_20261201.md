# World Days — Fast Track IA 3.0: five new institutional observances

**Cohort:** 2026-12-01 WHO/UNESCO five-source pilot.
**Scope:** app-owned generated content import (EN/IT/ES/FR/DE/PT), not
production Android release or independently certified human historical audit.

## Original-source editorial admission

This is a **separate** acceptance from research-only intake. The research
file continues to say \`publicationAuthorized:false\`; the
\`data/editorial/reviews/fasttrack3_institutional_5_admission_20261201.json\`
decision ledger is intentionally separate, pinned to research file Git blob
\`9c4a746a96732e75787158bcf2da2dfaf189e44a\`.

Primary institutional pages individually inspected 1 December 2026:

- WHO: [World Hand Hygiene Day](https://www.who.int/campaigns/world-hand-hygiene-day),
  5 May. WHO campaign began in 2009, not promoted as a proven formally
  designated international-day establishment year.
- WHO: [World Rabies Day](https://www.who.int/campaigns/world-rabies-day),
  28 September. Preventive public-health awareness observance, not a pure
  death-anniversary record.
- WHO/Europe: [World Polio Day](https://www.who.int/europe/campaigns/world-polio-day),
  24 October. Europe's 2002 polio-free certification is not the day’s
  establishment year.
- WHO: [World Leprosy Day](https://www.who.int/campaigns/world-leprosy-day),
  last Sunday in January, not permanently 25 January. India's 30 January
  national observance is not the global recurrence rule.
- UNESCO: [International Day against Violence and Bullying at School including
  Cyberbullying](https://www.unesco.org/en/days/against-school-violence-and-bullying),
  first Thursday of November. UNESCO's [2019 announcement](https://www.unesco.org/en/articles/new-international-day-against-violence-and-bullying-school-including-cyberbullying)
  supports the proclamation year; not confused with the year's campaign.

WHO campaigns receive \`RECOGNIZED_INSTITUTIONAL\`, never an invented World
Health Assembly formal designation. UNESCO receives \`OFFICIAL_UNESCO\`
with its original institutional source. WHO establishment years remain
\`null\`, matching the original researched drafts.

The original 30 narratives (5×6 locales) have been checked for source-grounded
main assertions, years, recurrence, title, authority, language completeness,
and no identical-English fallback. They are concise contextual narratives,
not long museum-style scholarly research, and not a physician's advice.
The build **reuses already authored translations**; this integration does
not call a new model or claim a human expert's independent certification.

## Deterministic generated pipeline

After the existing 1,111-ID source registry and 947-ID published legacy
catalog passes **all its pre-existing gates**, run:

\`\`\`bash
python3 -m unittest discover -s tests -p test_fasttrack3_institutional_five_import.py -v
python3 tool/fasttrack3_promote_institutional_five.py --publish
python3 tool/fasttrack3_promote_institutional_five.py --verify
python3 tool/build_content_pack.py
python3 tool/validate_content_pack.py
\`\`\`

The importer checks exact source SHA, separate admission, old runtime content
pack version, alias collisions, 2026/27/28 recurrence, 30 locale texts,
origin-index integrity and the final six language catalog parity.
A repeated import is a read-only verified no-op through the pure transform.
Partial prior promotion or content drift fails closed, never overwriting an ID.

| Audit counter | Old (historical) | Expected new app build |
| --- | ---: | ---: |
| Historical source registry (preserved) | 1,111 | 1,111 |
| Previously published canonical runtime | 947 | 952 |
| Actual user-visible observances after 4 retained scope exclusions | 943 | 948 |
| Shared global observances in current market views | 289 | 294 |
| New institutional canonical identities | 0 | 5 |
| New localized source-bound narratives | 0 | 30 |
| Historical already-complete origin cohort | 424/424 | preserved in Flutter bundle |
| Source-reviewed six-locale runtime statuses | 531 (107 earlier + 424 historical) | 536 (+5 new) |
| Historical exclusions retained | 4 | 4 |
| Content pack | 2026.11.30.62 | 2026.12.01.1 |

The importer produces
\`reports/fasttrack3_institutional_five/consumer_runtime_import.json\`,
a source-bound receipt tying 5 accepted canonical IDs, 30 locale articles
and generated date/metadata indexes to the new bundle version.
This is **build-time generated runtime truth** when exact-head CI succeeds,
not proof of physical Android device acceptance, a Play release or
real-time web hosting verification.

The legacy \`report_current_world_days_coverage.py\` and cohort 428 receipts
remain scoped to the old 947-ID baseline. Do not silently rewrite those
historical evidences as 952-ID audits.

## Follow-up production expansion

For future waves, create new independently reviewed admission decisions
and run the same generalized, data-driven importer architecture. Do not
increase institution research file cap above 50, copy third-party prose, invent
formal establishment years or auto-import raw source suggestions.

## Flutter bootstrap ordering

The normal Development checks build the full 952-ID catalog before invoking
`tool/bootstrap_platforms.sh`. Bootstrap recognizes the verified five-source
import receipt, reruns the exact source/locale/pack acceptance checks and
**does not regenerate the 947-ID legacy dataset over it**. In manually invoked
Web/Android workflows, the scaffold step can run before the content pipeline;
it retains the temporary legacy behavior, clearly logs a precontent-only
status, and the complete reviewed dataset must be rebuilt/imported later
before the final artifact is accepted. A source receipt mismatch fails closed
rather than silently replacing newly admitted entries.
