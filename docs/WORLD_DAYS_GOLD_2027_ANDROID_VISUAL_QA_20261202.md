# World Days 2027 — Gold Story design and Android QA

The user-approved International Day of Sport for Development and Peace is
already the universal Gold layout reference on main.

The QA branch adds 12 visual regression scenarios to the existing Flutter
Gold Story widget: 6 locales × (360dp/dark/200% text and 800dp/light/160%).
The tests verify localized headings, scrollability and missing overflows.
They are **not** real-device screenshots or pixel-perfect certification.

An isolated GitHub Actions workflow rebuilds the exact generated catalog,
validates release governance, executes Flutter tests/analyze and builds an
ARM64 release-mode QA APK with source SHA and APK SHA256.

No Play Store, production signing keys, UMP override, user-state migration,
public Web deploy or billing changes. Physical-device testing remains OPEN.
