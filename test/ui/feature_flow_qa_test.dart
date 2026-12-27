import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:world_days/app/world_days_app.dart';
import 'package:world_days/data/preferences_repository.dart';
import 'package:world_days/features/calendar/calendar_page.dart';
import 'package:world_days/features/discover/around_the_world_page.dart';
import 'package:world_days/features/saved/saved_page.dart';
import 'package:world_days/features/settings/settings_page.dart';
import 'package:world_days/features/today/today_page.dart';

import '../support/world_days_test_support.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('Today uses verified metadata when rich editorial is absent',
      (tester) async {
    final now = DateTime.now();
    final today = DateTime(now.year, now.month, now.day);
    final controller = await buildLoadedTestController(
      catalog: buildTestCatalog(date: today),
    );
    addTearDown(controller.dispose);

    await tester.pumpWidget(
      wrapTestApp(TodayPage(controller: controller)),
    );
    await tester.pumpAndSettle();

    expect(find.text('Today in 30 seconds'), findsOneWidget);
    expect(
      find.textContaining('Global Test Day is a verified observance in the World Days catalog'),
      findsOneWidget,
    );
    expect(tester.takeException(), isNull);
  });

  testWidgets('Settings theme, reminder and widget actions remain interactive',
      (tester) async {
    final notifications = FakeNotificationGateway(permissionGranted: true);
    final widget = FakeHomeWidgetGateway(pinSupported: true);
    final controller = await buildLoadedTestController(
      notifications: notifications,
      widget: widget,
    );
    addTearDown(controller.dispose);

    await tester.pumpWidget(
      wrapTestApp(SettingsPage(controller: controller)),
    );
    await tester.pumpAndSettle();

    await tester.tap(find.text('Dark'));
    await tester.pump();
    expect(controller.preferences.themeMode, ThemeMode.dark);

    await tester.scrollUntilVisible(
      find.text('Daily reminder'),
      250,
    );
    await tester.tap(find.text('Daily reminder'));
    await tester.pumpAndSettle();

    expect(controller.preferences.reminders.dailyEnabled, isTrue);
    expect(notifications.permissionCalls, 1);
    expect(notifications.reconcileCalls, greaterThanOrEqualTo(1));

    await tester.scrollUntilVisible(
      find.text('Add Today widget'),
      300,
    );
    await tester.tap(find.text('Add Today widget'));
    await tester.pumpAndSettle();

    expect(widget.syncCalls, greaterThanOrEqualTo(1));
    expect(widget.pinCalls, 1);
    expect(tester.takeException(), isNull);
  });

  testWidgets('Calendar filters national records without mutating profile market',
      (tester) async {
    final now = DateTime.now();
    final today = DateTime(now.year, now.month, now.day);
    final controller = await buildLoadedTestController(
      preferences: const UserPreferences(marketCode: 'IT'),
      catalog: buildTestCatalog(date: today),
    );
    addTearDown(controller.dispose);

    await tester.pumpWidget(
      wrapTestApp(CalendarPage(controller: controller)),
    );
    await tester.pumpAndSettle();

    expect(find.text('Global Test Day'), findsOneWidget);
    await tester.scrollUntilVisible(
      find.text('Italy Test Day'),
      180,
      scrollable: find.byType(Scrollable).first,
    );
    expect(find.text('Italy Test Day'), findsOneWidget);
    expect(find.text('Spain Test Day'), findsNothing);

    await tester.tap(find.byTooltip('Calendar filters'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('National').last);
    await tester.pump();
    Navigator.of(tester.element(find.text('National').last)).pop();
    await tester.pumpAndSettle();

    expect(find.text('Global Test Day'), findsNothing);
    await tester.scrollUntilVisible(
      find.text('Italy Test Day'),
      180,
      scrollable: find.byType(Scrollable).first,
    );
    expect(find.text('Italy Test Day'), findsOneWidget);
    expect(controller.preferences.marketCode, 'IT');
    expect(tester.takeException(), isNull);
  });

  testWidgets(
      'Mounted Calendar follows Settings market until explicit override and resets sheet control',
      (tester) async {
    tester.view.physicalSize = const Size(390, 844);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    final now = DateTime.now();
    final controller = await buildLoadedTestController(
      preferences: const UserPreferences(marketCode: 'IT', localeCode: 'en'),
      catalog: buildTestCatalog(date: DateTime(now.year, now.month, now.day)),
    );
    addTearDown(controller.dispose);
    await tester.pumpWidget(WorldDaysApp(controller: controller));
    await tester.pumpAndSettle();

    Future<void> goTo(String tab) async {
      final nav = find.byType(NavigationBar);
      final destination = find.descendant(
        of: nav,
        matching: find.byWidgetPredicate(
          (widget) => widget is NavigationDestination && widget.label == tab,
        ),
      );
      expect(destination, findsOneWidget);
      await tester.tap(destination);
      await tester.pumpAndSettle();
      expect(tester.widget<NavigationBar>(nav).selectedIndex,
          tab == 'Calendar' ? 1 : 4);
    }

    final field = find.byType(DropdownButtonFormField<String>);
    Future<void> setSettingsMarket(String code) async {
      await goTo('Settings');
      await tester.scrollUntilVisible(field, 200,
          scrollable: find.byType(Scrollable).first);
      if (code == 'GLOBAL') {
        // Exercise the real Settings form's selection callback for the second
        // profile change. The long platform dropdown popup is not under test
        // here; the first profile change still uses an actual menu tap.
        final dropdownFinder = find.descendant(
          of: field,
          matching: find.byType(DropdownButton<String>),
        );
        expect(dropdownFinder, findsOneWidget);
        final dropdown = tester.widget<DropdownButton<String>>(dropdownFinder);
        expect(dropdown.value, 'ES');
        expect(
          dropdown.items!.where((item) => item.value == code),
          hasLength(1),
        );
        expect(dropdown.onChanged, isNotNull);
        dropdown.onChanged!(code);
      } else {
        expect(code, 'ES');
        await tester.tap(field);
        await tester.pumpAndSettle();
        await tester.tap(find.textContaining('Spain').last);
      }
      await tester.pumpAndSettle();
      expect(tester.state<FormFieldState<String>>(field).value, code);
      expect(controller.preferences.marketCode, code);
      await goTo('Calendar');
    }

    Future<void> openFilters() async {
      await tester.tap(find.byTooltip('Calendar filters'));
      await tester.pumpAndSettle();
    }

    String? marketFieldValue() =>
        tester.state<FormFieldState<String>>(field).value;

    Future<void> closeFilters() async {
      Navigator.of(tester.element(field)).pop();
      await tester.pumpAndSettle();
    }

    await goTo('Calendar');
    await openFilters();
    expect(marketFieldValue(), 'IT');
    await closeFilters();

    // The real Settings page changes the profile while Calendar is kept
    // mounted in the app shell's IndexedStack. No override was requested.
    await setSettingsMarket('ES');
    await tester.scrollUntilVisible(find.text('Spain Test Day'), 180,
        scrollable: find.byType(Scrollable).first);
    expect(find.text('Spain Test Day'), findsOneWidget);
    expect(find.text('Italy Test Day'), findsNothing);
    await openFilters();
    expect(marketFieldValue(), 'ES');

    // An explicit alternate filter is local to this calendar.
    await tester.tap(field);
    await tester.pumpAndSettle();
    await tester.tap(find.textContaining('Italy').last);
    await tester.pumpAndSettle();
    expect(marketFieldValue(), 'IT');
    expect(controller.preferences.marketCode, 'ES');
    await closeFilters();
    await tester.scrollUntilVisible(find.text('Italy Test Day'), 180,
        scrollable: find.byType(Scrollable).first);
    expect(find.text('Italy Test Day'), findsOneWidget);
    expect(find.text('Spain Test Day'), findsNothing);

    // Changing the profile again retains the deliberate local override.
    await setSettingsMarket('GLOBAL');
    await openFilters();
    expect(marketFieldValue(), 'IT');
    await tester.scrollUntilVisible(find.text('Clear filters'), 250,
        scrollable: find.byType(Scrollable).last);
    await tester.tap(find.text('Clear filters'));
    await tester.pumpAndSettle();
    // The visible FormField value itself must reset before closing the sheet.
    expect(marketFieldValue(), 'GLOBAL');
    expect(controller.preferences.marketCode, 'GLOBAL');
    await closeFilters();
    expect(find.text('Italy Test Day'), findsNothing);
    expect(find.text('Spain Test Day'), findsNothing);
    await tester.scrollUntilVisible(find.text('Global Test Day'), 180,
        scrollable: find.byType(Scrollable).first);
    expect(find.text('Global Test Day'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('Around the World browsing is transient to profile market',
      (tester) async {
    final controller = await buildLoadedTestController(
      preferences: const UserPreferences(marketCode: 'IT'),
    );
    addTearDown(controller.dispose);

    await tester.pumpWidget(
      wrapTestApp(AroundTheWorldPage(controller: controller)),
    );
    await tester.pumpAndSettle();

    expect(find.text('Italy Test Day'), findsOneWidget);

    await tester.tap(find.byType(DropdownButtonFormField<String?>));
    await tester.pumpAndSettle();
    await tester.tap(find.textContaining('Spain').last);
    await tester.pumpAndSettle();

    expect(find.text('Spain Test Day'), findsOneWidget);
    expect(find.text('Italy Test Day'), findsNothing);
    expect(controller.preferences.marketCode, 'IT');
  });

  testWidgets('GLOBAL Around the World starts neutral and exposes empty states',
      (tester) async {
    final controller = await buildLoadedTestController();
    addTearDown(controller.dispose);

    await tester.pumpWidget(
      wrapTestApp(AroundTheWorldPage(controller: controller)),
    );
    await tester.pumpAndSettle();

    expect(controller.preferences.marketCode, 'GLOBAL');
    expect(find.text('Choose a country'), findsWidgets);
    expect(find.text('Italy Test Day'), findsNothing);

    await tester.tap(find.byType(DropdownButtonFormField<String?>));
    await tester.pumpAndSettle();
    await tester.tap(find.textContaining('France').last);
    await tester.pumpAndSettle();

    expect(find.text('No verified national observances are available for this country yet.'), findsOneWidget);
    expect(controller.preferences.marketCode, 'GLOBAL');
    expect(tester.takeException(), isNull);
  });

  testWidgets('Saved surfaces followed categories and reminder subscriptions',
      (tester) async {
    final controller = await buildLoadedTestController(
      preferences: const UserPreferences(
        reminders: ReminderPreferences(
          dailyEnabled: true,
          categoryEnabled: true,
          followedCategories: {'HEALTH'},
        ),
      ),
    );
    addTearDown(controller.dispose);

    await tester.pumpWidget(
      wrapTestApp(SavedPage(controller: controller)),
    );
    await tester.pumpAndSettle();

    expect(find.text('Followed categories'), findsOneWidget);
    expect(find.text('Health & wellbeing'), findsOneWidget);
    expect(find.text('Reminder subscriptions'), findsOneWidget);
    expect(find.text('Daily reminder'), findsOneWidget);
    expect(find.text('Category reminders'), findsOneWidget);
    expect(find.text('Manage in Settings'), findsOneWidget);

    await tester.tap(find.text('Manage in Settings'));
    await tester.pumpAndSettle();

    expect(find.text('Settings'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('Saved favorite opens detail without losing saved state',
      (tester) async {
    final controller = await buildLoadedTestController(
      preferences: const UserPreferences(
        favoriteIds: {'global-test-day'},
        recentIds: ['italy-test-day'],
      ),
    );
    addTearDown(controller.dispose);

    await tester.pumpWidget(
      wrapTestApp(SavedPage(controller: controller)),
    );
    await tester.pumpAndSettle();

    expect(find.text('Global Test Day'), findsOneWidget);
    expect(find.text('Italy Test Day'), findsOneWidget);

    await tester.tap(find.text('Global Test Day'));
    await tester.pumpAndSettle();

    expect(find.text('Global Test Day'), findsWidgets);
    expect(find.text('At a glance'), findsOneWidget);
    expect(find.text('Established'), findsOneWidget);
    expect(find.text('*'), findsOneWidget);
    // The narrative is lower in the lazy ListView; this saved-state
    // regression only needs to assert the above-the-fold facts card.
    expect(find.byKey(const ValueKey<String>('detail-facts-card')),
        findsOneWidget);
    expect(find.text('Editorial article coming next'), findsNothing);
    expect(controller.isFavorite('global-test-day'), isTrue);
    expect(tester.takeException(), isNull);
  });

  testWidgets('Settings survives 360dp width with 200 percent text scale',
      (tester) async {
    tester.view.physicalSize = const Size(360, 800);
    tester.view.devicePixelRatio = 1;
    tester.platformDispatcher.textScaleFactorTestValue = 2;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);

    final controller = await buildLoadedTestController(
      notifications: FakeNotificationGateway(supported: false),
      widget: FakeHomeWidgetGateway(supported: false),
    );
    addTearDown(controller.dispose);

    await tester.pumpWidget(
      wrapTestApp(SettingsPage(controller: controller)),
    );
    await tester.pumpAndSettle();

    expect(find.text('Settings'), findsOneWidget);
    expect(find.text('Theme'), findsOneWidget);
    expect(tester.takeException(), isNull);

    final darkText = find.text('Dark');
    expect(darkText, findsOneWidget);
    final size = tester.getSize(darkText);
    expect(size.height, greaterThan(0));
  });
}
