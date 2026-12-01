import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:world_days/core/widgets/observance_card.dart';
import 'package:world_days/data/catalog_repository.dart';
import 'package:world_days/data/preferences_repository.dart';
import 'package:world_days/features/discover/around_the_world_page.dart';

import '../support/world_days_test_support.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  late CatalogSnapshot catalog;

  setUpAll(() async {
    catalog = await const CatalogRepository().load();
  });

  testWidgets('Italy shows the source-grounded national + expanding global layers lazily',
      (tester) async {
    tester.view.physicalSize = const Size(390, 844);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    final controller = await buildLoadedTestController(
      catalog: catalog,
      preferences: const UserPreferences(marketCode: 'IT'),
    );
    addTearDown(controller.dispose);

    await tester.pumpWidget(
      wrapTestApp(AroundTheWorldPage(controller: controller)),
    );
    await tester.pumpAndSettle();

    final nationalCount = controller.recordsForMarket('IT').length;
    final globalCount =
        controller.recordsForMarket('GLOBAL', includeGlobal: true).length;
    final allLabel = 'All · ' + (nationalCount + globalCount).toString();
    final globalLabel = 'Global · ' + globalCount.toString();
    expect(nationalCount, 27);
    expect(globalCount, greaterThanOrEqualTo(291));
    expect(find.text(allLabel), findsOneWidget);
    expect(find.text('National · 27'), findsOneWidget);
    expect(find.text(globalLabel), findsOneWidget);
    // The second sliver is below the viewport and should not be mounted yet.
    expect(find.byType(SliverList), findsOneWidget);
    expect(find.byType(ObservanceCard).evaluate().length, lessThan(30));
    expect(tester.takeException(), isNull);

    await tester.tap(find.text(globalLabel));
    await tester.pumpAndSettle();
    expect(find.text(globalLabel), findsOneWidget);
    expect(find.byType(SliverList), findsOneWidget);
    expect(controller.preferences.marketCode, 'IT');
    expect(tester.takeException(), isNull);
  });

  // Country selector and lazy list must accept all six newly admitted markets.
  const markets = <(String, int, String)>[
    ('CA', 32, 'fr'),
    ('AU', 3, 'en'),
    ('BR', 3, 'pt'),
    ('MX', 3, 'es'),
    ('IN', 2, 'de'),
    ('JP', 3, 'it'),
  ];
  // Source-verified Wave04: all fifteen new countries must remain selectable.
  const wave04Markets = <(String, int, String)>[
    ('CZ', 28, 'it'),
    ('SK', 29, 'es'),
    ('NO', 7, 'fr'),
    ('FI', 23, 'de'),
    ('SE', 3, 'pt'),
    ('PL', 20, 'en'),
    ('IE', 4, 'it'),
    ('NL', 4, 'es'),
    ('ZA', 6, 'fr'),
    ('PH', 89, 'de'),
    ('NZ', 3, 'pt'),
    ('SG', 2, 'en'),
    ('KR', 57, 'it'),
    ('AR', 7, 'es'),
    ('PE', 7, 'fr'),
  ];
  // Wave06: source-approved national market admissions must render with locale fallback.
  const wave06Markets = <(String, int, String)>[
    ('MT', 10, 'it'),
    ('HR', 6, 'de'),
    ('CY', 7, 'fr'),
  ];
  for (final market in wave06Markets) {
    testWidgets('Wave06 ${market.$1}: available in ${market.$3} at 320px',
        (tester) async {
      tester.view.physicalSize = const Size(320, 844);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      final controller = await buildLoadedTestController(
        catalog: catalog,
        preferences: UserPreferences(marketCode: market.$1),
      );
      addTearDown(controller.dispose);
      await tester.pumpWidget(
        wrapTestApp(
          AroundTheWorldPage(controller: controller),
          locale: Locale(market.$3),
        ),
      );
      await tester.pumpAndSettle();
      expect(controller.recordsForMarket(market.$1), hasLength(market.$2));
      expect(find.byType(ChoiceChip), findsNWidgets(3));
      expect(find.byType(ObservanceCard).evaluate().length, lessThan(30));
      expect(tester.takeException(), isNull);
    });
  }

  const wave07Markets = <(String, int, String)>[
    ('EE', 20, 'it'),
    ('LV', 7, 'es'),
    ('LT', 8, 'fr'),
    ('IS', 5, 'de'),
    ('LU', 3, 'pt'),
  ];
  for (final market in wave07Markets) {
    testWidgets('Wave07 ${market.$1} locale ${market.$3} 320px browse',
        (tester) async {
      tester.view.physicalSize = const Size(320, 844);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      final controller = await buildLoadedTestController(
        catalog: catalog,
        preferences: UserPreferences(marketCode: market.$1),
      );
      addTearDown(controller.dispose);
      await tester.pumpWidget(
        wrapTestApp(
          AroundTheWorldPage(controller: controller),
          locale: Locale(market.$3),
        ),
      );
      await tester.pumpAndSettle();
      expect(controller.recordsForMarket(market.$1), hasLength(market.$2));
      expect(find.byType(ChoiceChip), findsNWidgets(3));
      expect(find.byType(ObservanceCard).evaluate().length, lessThan(30));
      expect(tester.takeException(), isNull);
    });
  }

  for (final market in wave04Markets) {
    testWidgets('Wave04 ${market.$1}: national/global 320px without overflow',
        (tester) async {
      tester.view.physicalSize = const Size(320, 844);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      final controller = await buildLoadedTestController(
        catalog: catalog,
        preferences: UserPreferences(marketCode: market.$1),
      );
      addTearDown(controller.dispose);
      await tester.pumpWidget(
        wrapTestApp(
          AroundTheWorldPage(controller: controller),
          locale: Locale(market.$3),
        ),
      );
      await tester.pumpAndSettle();
      expect(controller.recordsForMarket(market.$1), hasLength(market.$2));
      expect(find.byType(ChoiceChip), findsNWidgets(3));
      expect(find.byType(ObservanceCard).evaluate().length, lessThan(30));
      expect(tester.takeException(), isNull);
    });
  }

  for (final market in markets) {
    testWidgets('Wave03 ${market.$1} is browseable in ${market.$3} at 320px',
        (tester) async {
      tester.view.physicalSize = const Size(320, 844);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      final controller = await buildLoadedTestController(
        catalog: catalog,
        preferences: UserPreferences(marketCode: market.$1),
      );
      addTearDown(controller.dispose);
      await tester.pumpWidget(
        wrapTestApp(
          AroundTheWorldPage(controller: controller),
          locale: Locale(market.$3),
        ),
      );
      await tester.pumpAndSettle();
      expect(controller.recordsForMarket(market.$1), hasLength(market.$2));
      expect(find.byType(ChoiceChip), findsNWidgets(3));
      expect(find.byType(ObservanceCard).evaluate().length, lessThan(30));
      expect(controller.preferences.marketCode, market.$1);
      expect(tester.takeException(), isNull);
    });
  }

  test('national source is not conflated with world scope', () async {
    final national = catalog.records.where((r) => r.scope == 'NATIONAL').toList();
    final global = catalog.records.where((r) => r.scope == 'GLOBAL').toList();
    expect(catalog.records.length, greaterThanOrEqualTo(945));
    expect(national.length, 654);
    expect(global.length, greaterThanOrEqualTo(291));
    expect(national.every((r) => r.countries.length == 1), isTrue);
    expect(global.every((r) => r.countries.isEmpty), isTrue);
    expect(catalog.byId.containsKey('italian-mafia-victims-remembrance-day'), isTrue);
    expect(catalog.byId.containsKey('spain-democratic-memory-victims-day'), isTrue);
  });
}
