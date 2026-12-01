# World Days 2027 — Design-App Daily Editorial Color (Wave 1)

**Factory baseline** `App-Factory-Core@376a588608a3bbe32e01262c334e0ee9f6c5e50c` (CURRENT master v27, Golden Index v31).
**Design donor** `riccardopinato/Design-App@898096fc952cfaa5cfa450f9c844ef9fe48ed864` — `PER_APP/world-days.md`, `registry/DESIGN_REGISTRY.yaml`, STYLE-E (Daily Editorial Color), DS-001, DS-007, DS-008, DS-011.
**Consumer baseline** `World-Days@d3b03ccc01f9ce1faae2149905c1f0fff3251d92`.

This is first-party Dart adaptation of the approved original brand identity. No external CSS/TSX/SwiftUI port or third-party assets are copied.

## Implemented code changes

- Shared design tokens: unchanged violet brand seed, card/hero radii, artwork sizes, 48dp target policy, subtle motion.
- Material 3: editorial typography with better reading rhythm, low-elevation outlined cards; consistent light/dark.
- Observance card: category-specific vertical gradient marker, native offline category artwork, better title/authority typography and existing favorite/navigation callbacks.
- Today: branded date label, navigable hero directional affordance and shared editorial section headers.
- Discover: branded Around the World link, subtle semantic category filter tint, unified headings; no change to search/filter/surprise algorithms.
- Calendar: framed month grid, distinct selected/current day, clear selected date; no recurrence/filter changes.
- Around the World: unified headings and spacing; unchanged national/global separation and lazy list.
- Detail/Saved/Settings: consistent section headers across reading and preference surfaces; no data, user settings or business logic changes.

## Acceptance and release boundaries

- Run Flutter analyzer, all widget tests (including Design-App pilot 360/412/800, 160/200% font, dark/landscape/insets), civil recurrence and Web build on exact PR HEAD.
- Android compile evidence must be separately tied to exact source SHA. Physical-device screenshot comparisons are not generated or certified by code tests.
- Product catalog stays **1005 canonical / 1001 visible**, 424 historical stories preserved; no modification to sources, editorial data, privacy, billing or monetization.
- This is Wave 1. Pixel-perfect final 2027 aesthetic and real-device visual acceptance remain OPEN. No public Store/Web deployment.
