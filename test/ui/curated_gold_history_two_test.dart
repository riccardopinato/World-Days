import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:world_days/data/catalog_repository.dart';
import 'package:world_days/data/origin_review_repository.dart';
import 'package:world_days/features/detail/universal_origin_story_card.dart';
import 'package:world_days/l10n/app_localizations.dart';

import '../support/world_days_test_support.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  late CatalogSnapshot snapshot;
  late Map<String, Map<String, dynamic>> ledger;
  setUpAll(() async {
    debugPrint('GOLD_DIAG: catalog load start');
    snapshot = await const CatalogRepository().load();
    debugPrint('GOLD_DIAG: catalog load done');
    debugPrint('GOLD_DIAG: ledger load start (setUpAll real async)');
    ledger = await OriginReviewRepository.load();
    debugPrint('GOLD_DIAG: ledger load done');
  });

  const dayIds = [
    'international-asteroid-day',
    'global-day-of-parents',
  ];

  for (final day in dayIds) {
    for (final language in const ['es', 'fr', 'de', 'pt']) {
      testWidgets('$day — sourced historical founder in $language at 360dp',
          (tester) async {
        tester.view.physicalSize = const Size(360, 800);
        tester.view.devicePixelRatio = 1;
        addTearDown(tester.view.resetPhysicalSize);
        addTearDown(tester.view.resetDevicePixelRatio);

        final row = ledger[day]!;
        expect(row['sourceSixLocalePreviewQualified'], true);
        expect(row['sourceStructuredLocaleCodes'],
            ['en', 'it', 'es', 'fr', 'de', 'pt']);
        expect(row['runtimeRichEditorialApproved'], false);
        final locales =
            (row['primaryResearch'] as Map)['locale'] as Map;
        final localized = locales[language] as Map;
        final record = snapshot.byId[day]!;

        debugPrint('GOLD_DIAG: $day/$language pumpWidget start');
        await tester.pumpWidget(
          wrapTestApp(
            Scaffold(
              body: SafeArea(
                child: SingleChildScrollView(
                  child: Builder(
                    builder: (context) => UniversalOriginStoryCard(
                      observance: record,
                      localeCode: language,
                      editorial: snapshot.editorialFor(day, language),
                      l10n: AppLocalizations.of(context),
                    ),
                  ),
                ),
              ),
            ),
            locale: Locale(language),
          ),
        );
        // All origin data are preloaded and immutable. Never wait for
        // unrelated persistent animations during content acceptance tests.
        debugPrint('GOLD_DIAG: $day/$language pumpWidget done');
        await tester.pump();
        await tester.pump(const Duration(milliseconds: 200));
        expect(find.text(localized['heading'] as String), findsOneWidget);
        expect(find.text(localized['origin'] as String), findsOneWidget);
        expect(find.text(localized['promoter'] as String), findsOneWidget);
        expect(tester.takeException(), isNull);
        debugPrint('GOLD_DIAG: $day/$language assertions done');
      }, timeout: const Timeout(Duration(seconds: 90)));
    }
  }
}
