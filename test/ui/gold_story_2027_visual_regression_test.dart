import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:world_days/data/catalog_repository.dart';
import 'package:world_days/features/detail/universal_origin_story_card.dart';
import 'package:world_days/l10n/app_localizations.dart';

import '../support/world_days_test_support.dart';

/// Real 2027 Gold story: same nine-section contract in all six locales.
/// Widget tests do not constitute screenshot/device design certification.
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  late CatalogSnapshot snapshot;
  setUpAll(() async {
    snapshot = await const CatalogRepository().load();
  });

  const locales = <String, String>{
    'en': 'How it began',
    'it': 'Come è nata',
    'es': 'Cómo surgió',
    'fr': 'Comment elle est née',
    'de': 'Wie sie entstand',
    'pt': 'Como surgiu',
  };
  const scenarios = <({String name, Size size, double scale, ThemeMode theme})>[
    (name: '360dp / 200% / dark', size: Size(360, 800),
     scale: 2, theme: ThemeMode.dark),
    (name: '800dp / 160% / light', size: Size(800, 1200),
     scale: 1.6, theme: ThemeMode.light),
  ];

  for (final entry in locales.entries) {
    for (final scenario in scenarios) {
      testWidgets('2027 Gold ${entry.key}: ${scenario.name}', (tester) async {
        tester.view.physicalSize = scenario.size;
        tester.view.devicePixelRatio = 1;
        addTearDown(tester.view.resetPhysicalSize);
        addTearDown(tester.view.resetDevicePixelRatio);

        const id = 'international-day-of-sport-for-development-and-peace';
        final record = snapshot.byId[id]!;
        await tester.pumpWidget(
          wrapTestApp(
            MediaQuery(
              data: MediaQueryData(
                size: scenario.size,
                textScaler: TextScaler.linear(scenario.scale),
                disableAnimations: true,
              ),
              child: Scaffold(
                body: SafeArea(
                  child: SingleChildScrollView(
                    padding: const EdgeInsets.all(16),
                    child: Builder(
                      builder: (context) => UniversalOriginStoryCard(
                        observance: record,
                        localeCode: entry.key,
                        editorial: snapshot.editorialFor(id, entry.key),
                        l10n: AppLocalizations.of(context),
                      ),
                    ),
                  ),
                ),
              ),
            ),
            locale: Locale(entry.key),
            themeMode: scenario.theme,
          ),
        );
        await tester.pumpAndSettle();
        expect(find.byType(UniversalOriginStoryCard), findsOneWidget);
        expect(find.text(entry.value), findsOneWidget);
        expect(tester.takeException(), isNull);
        await tester.drag(find.byType(SingleChildScrollView), const Offset(0, -300));
        await tester.pumpAndSettle();
        expect(tester.takeException(), isNull);
      });
    }
  }
}
