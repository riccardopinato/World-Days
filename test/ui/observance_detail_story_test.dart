import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:world_days/data/catalog_repository.dart';
import 'package:world_days/features/detail/observance_detail_page.dart';
import 'package:world_days/features/calendar/calendar_page.dart';
import 'package:world_days/domain/occurrence.dart';
import 'package:intl/intl.dart';
import 'package:world_days/domain/editorial_entry.dart';
import 'package:world_days/domain/year_override.dart';
import 'package:world_days/core/widgets/observance_card.dart';

import '../support/world_days_test_support.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  // Bundled asset loading must complete outside WidgetTester's fake-async
  // zone: awaiting rootBundle inside testWidgets may stall flutter test.
  late CatalogSnapshot snapshot;
  setUpAll(() async {
    snapshot = await const CatalogRepository().load();
  });

  testWidgets('Africa detail shows source-backed 1989 and original Italian story',
      (tester) async {
    final record = snapshot.byId['africa-industrialization-day']!;
    final controller = await buildLoadedTestController(catalog: snapshot);
    addTearDown(controller.dispose);

    await tester.pumpWidget(
      wrapTestApp(
        ObservanceDetailPage(observance: record, controller: controller),
        locale: const Locale('it'),
      ),
    );
    await tester.pump(const Duration(milliseconds: 200));

    final facts = find.byKey(
      const ValueKey<String>('detail-facts-card'),
    );
    expect(facts, findsOneWidget);
    expect(tester.widget<Card>(facts).color, isNull,
        reason: 'Existing lavender theme/card surface must be unchanged');
    expect(find.text('In breve'), findsOneWidget);
    expect(find.text('1989'), findsOneWidget);
    expect(find.textContaining('novembre'), findsWidgets);
    expect(tester.takeException(), isNull);

    final italianStory =
        snapshot.editorialFor('africa-industrialization-day', 'it')!;
    expect(italianStory.hook, contains('E se una parte'));
    expect(italianStory.origin, contains('1989'));
    expect(italianStory.whyThisDate, isNotEmpty);
    expect(tester.takeException(), isNull);
  });

  testWidgets('unknown establishment is shown as *, never invented',
      (tester) async {
    final record = snapshot.byId['world-habitat-day']!;
    final controller = await buildLoadedTestController(catalog: snapshot);
    addTearDown(controller.dispose);

    await tester.pumpWidget(wrapTestApp(
      ObservanceDetailPage(observance: record, controller: controller),
      locale: const Locale('it'),
    ));
    await tester.pump(const Duration(milliseconds: 200));

    expect(find.text('In breve'), findsOneWidget);
    expect(find.text('*'), findsOneWidget);
    expect(find.textContaining("L'anno di istituzione"), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('date detail uses the exact indexed cross-year range',
      (tester) async {
    final fixture = buildTestCatalog();
    final controller = await buildLoadedTestController(
      catalog: CatalogSnapshot(
        records: fixture.records,
        byId: fixture.byId,
        occurrences2026: [
          ObservanceOccurrence(
            observanceId: testGlobalObservance.id,
            start: DateTime.utc(2026, 12, 29),
            end: DateTime.utc(2027, 1, 4),
          ),
        ],
        editorialByLocale: const {
          'en': {
            'global-test-day': EditorialEntry(
              observanceId: 'global-test-day',
              locale: 'en',
              status: 'REVIEWED',
              summary: 'Synthetic summary',
              whyItMatters: '',
              waysToTakePart: [],
              lastReviewedAt: '',
              sourcePolicy: 'test',
            ),
          },
        },
        yearOverrides: const [
          ObservanceYearOverride(
            observanceId: 'global-test-day',
            year: 2026,
            campaignTheme: 'Synthetic 2026 theme',
            campaignUrl: '',
            verifiedAt: '',
          ),
          ObservanceYearOverride(
            observanceId: 'global-test-day',
            year: 2027,
            campaignTheme: 'Synthetic 2027 theme',
            campaignUrl: '',
            verifiedAt: '',
          ),
        ],
        datasetVersion: 'test-cross-year',
      ),
    );
    addTearDown(controller.dispose);

    final date = DateTime(2027, 1, 2);
    final facts = find.byKey(const ValueKey<String>('detail-facts-card'));
    final expected = 'December 29, 2026 — January 4, 2027';

    Future<void> open(DateTime? referenceDate) async {
      await tester.pumpWidget(wrapTestApp(
        ObservanceDetailPage(
          observance: testGlobalObservance,
          controller: controller,
          referenceDate: referenceDate,
        ),
      ));
      await tester.pumpAndSettle();
      await tester.scrollUntilVisible(facts, 180,
          scrollable: find.byType(Scrollable).first);
      await tester.pumpAndSettle();
    }

    await open(date);
    expect(find.descendant(of: facts, matching: find.text(expected)),
        findsOneWidget);
    await tester.scrollUntilVisible(find.text('Synthetic 2026 theme'), 180,
        scrollable: find.byType(Scrollable).first);
    await tester.pumpAndSettle();
    expect(find.text('Synthetic 2026 theme'), findsOneWidget);
    expect(find.text('Synthetic 2027 theme'), findsNothing);
    await tester.pumpWidget(const SizedBox.shrink());
    await tester.pump();
    await open(date);
    expect(find.descendant(of: facts, matching: find.text(expected)),
        findsOneWidget);
    // Unspecified date context retains the usual recurrence facts, rather
    // than inventing a date from the synthetic bundled occurrence.
    await tester.pumpWidget(const SizedBox.shrink());
    await tester.pump();
    await open(null);
    expect(find.descendant(of: facts, matching: find.text(expected)),
        findsNothing);
    await open(DateTime(2027, 1, 5));
    expect(find.descendant(of: facts, matching: find.text('Date not yet verified')),
        findsOneWidget);
    expect(find.descendant(of: facts, matching: find.text(expected)),
        findsNothing);
    expect(tester.takeException(), isNull);
  });

  testWidgets('calendar selection keeps next-year date when opening detail',
      (tester) async {
    final record = snapshot.byId['africa-industrialization-day']!;
    final controller = await buildLoadedTestController(catalog: snapshot);
    addTearDown(controller.dispose);
    final now = DateTime.now();
    final target = DateTime(now.year + 1, 11, 20);

    await tester.pumpWidget(wrapTestApp(
      CalendarPage(controller: controller),
    ));
    await tester.pumpAndSettle();
    final nextMonth = find.byTooltip('Next month');
    final calendarScrollElement = tester.element(
      find.ancestor(of: nextMonth, matching: find.byType(Scrollable)),
    );
    // The calendar contains a nested, non-scrollable GridView. Retain the
    // real outer Scrollable even when the month controls leave the viewport.
    final calendarScroll = find.byElementPredicate(
      (element) => identical(element, calendarScrollElement),
    );
    final months = (target.year - now.year) * 12 + target.month - now.month;
    for (var i = 0; i < months; i++) {
      await tester.scrollUntilVisible(nextMonth, 180,
          scrollable: calendarScroll);
      await tester.pumpAndSettle();
      expect(nextMonth.hitTestable(), findsOneWidget);
      await tester.tap(nextMonth);
      await tester.pumpAndSettle();
    }

    final day = find.descendant(
      of: find.byType(GridView),
      matching: find.text('20'),
    );
    await tester.scrollUntilVisible(day, 180, scrollable: calendarScroll);
    await tester.pumpAndSettle();
    expect(day.hitTestable(), findsOneWidget);
    await tester.tap(day);
    await tester.pumpAndSettle();

    final title = find.descendant(
      of: find.byType(ObservanceCard),
      matching: find.text(record.title),
    );
    await tester.scrollUntilVisible(title, 220,
        scrollable: calendarScroll);
    await tester.pumpAndSettle();
    expect(title.hitTestable(), findsOneWidget);
    await tester.tap(title);
    await tester.pumpAndSettle();
    final detail = tester.widget<ObservanceDetailPage>(
      find.byType(ObservanceDetailPage),
    );
    expect(detail.referenceDate, target);
    final facts = find.byKey(const ValueKey<String>('detail-facts-card'));
    final detailScroll = find.descendant(
      of: find.byType(ListView),
      matching: find.byType(Scrollable),
    );
    expect(detailScroll, findsOneWidget);
    await tester.scrollUntilVisible(facts, 180, scrollable: detailScroll);
    await tester.pumpAndSettle();
    expect(
      find.descendant(
        of: facts,
        matching: find.text(DateFormat.yMMMMd('en').format(target)),
      ),
      findsOneWidget,
    );
    expect(tester.takeException(), isNull);
  });

  testWidgets('facts card survives small phone and 200 percent text scale',
      (tester) async {
    tester.view.physicalSize = const Size(360, 800);
    tester.view.devicePixelRatio = 1;
    tester.platformDispatcher.textScaleFactorTestValue = 2;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);

    final record = snapshot.byId['africa-industrialization-day']!;
    final controller = await buildLoadedTestController(catalog: snapshot);
    addTearDown(controller.dispose);

    await tester.pumpWidget(wrapTestApp(
      ObservanceDetailPage(observance: record, controller: controller),
      locale: const Locale('it'),
    ));
    await tester.pump(const Duration(milliseconds: 200));

    // The large-text hero is taller than a 360x800 viewport, so the
    // lazy ListView doesn't build the facts card until it enters view.
    // Verify it becomes reachable by actual user scrolling.
    final facts = find.byKey(
      const ValueKey<String>('detail-facts-card'),
    );
    for (var i = 0; i < 12 && facts.evaluate().isEmpty; i++) {
      await tester.drag(find.byType(ListView).first, const Offset(0, -240));
      await tester.pump(const Duration(milliseconds: 40));
    }
    expect(facts, findsOneWidget);
    expect(tester.takeException(), isNull);
  });
}
