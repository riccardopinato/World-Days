import 'dart:async';
import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:world_days/app/app_controller.dart';
import 'package:world_days/core/retention/retention_target.dart';
import 'package:world_days/core/notifications/reminder_plan.dart';
import 'package:world_days/data/preferences_repository.dart';

import '../support/world_days_test_support.dart';

class _DelayedNotificationGateway extends FakeNotificationGateway {
  final firstStarted = Completer<void>();
  final releaseFirst = Completer<void>();
  bool failFirst = false;
  int started = 0;

  @override
  Future<void> reconcile(Iterable<PlannedNotification> plan) async {
    final snapshot = plan.toList(growable: false);
    started++;
    if (started == 1) {
      firstStarted.complete();
      await releaseFirst.future;
      if (failFirst) throw StateError('injected reconciliation failure');
    }
    await super.reconcile(snapshot);
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('malformed preference fields do not erase other saved state', () async {
    SharedPreferences.setMockInitialValues({
      'world_days_preferences_v1': jsonEncode({
        'favoriteIds': [testGlobalObservance.id, null, 123],
        'recentIds': 'malformed',
        'themeMode': 'dark',
        'localeCode': 'IT-it',
        'marketCode': ' it ',
        'streak': 'malformed',
        'reminders': {'dailyEnabled': true, 'dailyHour': 11},
      }),
    });
    final repository = PreferencesRepository();

    final recovered = await repository.load();
    expect(recovered.favoriteIds, {testGlobalObservance.id});
    expect(recovered.recentIds, isEmpty);
    expect(recovered.themeMode.name, 'dark');
    expect(recovered.localeCode, 'it');
    expect(recovered.marketCode, 'IT');
    expect(recovered.streak, 0);
    expect(recovered.reminders.dailyEnabled, isTrue);
    expect(recovered.reminders.dailyHour, 11);

    await repository.save(recovered.copyWith(streak: 1));
    final reloaded = await repository.load();
    expect(reloaded.favoriteIds, recovered.favoriteIds);
    expect(reloaded.reminders.dailyEnabled, isTrue);
    expect(reloaded.localeCode, 'it');
    expect(reloaded.marketCode, 'IT');
    expect(reloaded.streak, 1);
  });

  test('invalid favorites and selector values preserve valid history', () async {
    SharedPreferences.setMockInitialValues({
      'world_days_preferences_v1': jsonEncode({
        'favoriteIds': {'not': 'a list'},
        'recentIds': ['latest', 'earlier'],
        'localeCode': 'unknown',
        'marketCode': 'not-a-market',
        'streak': 3,
        'lastOpenDate': '2026-12-27',
      }),
    });
    final recovered = await PreferencesRepository().load();

    expect(recovered.favoriteIds, isEmpty);
    expect(recovered.recentIds, ['latest', 'earlier']);
    expect(recovered.localeCode, isNull);
    expect(recovered.marketCode, 'GLOBAL');
    expect(recovered.streak, 3);
    expect(recovered.lastOpenDate, '2026-12-27');
  });

  test('nonfinite reminder values do not discard other preference fields', () {
    final recovered = UserPreferences.fromJson({
      'favoriteIds': [testGlobalObservance.id],
      'recentIds': ['latest'],
      'streak': 3,
      'reminders': {
        'dailyEnabled': true,
        'dailyHour': double.infinity,
        'dailyMinute': double.nan,
        'weeklyEnabled': true,
        'weeklyHour': 99,
        'weeklyMinute': -2,
        'weeklyWeekday': DateTime.friday,
        'followedCategories': ['PLANET'],
      },
    });

    expect(recovered.favoriteIds, {testGlobalObservance.id});
    expect(recovered.recentIds, ['latest']);
    expect(recovered.streak, 3);
    expect(recovered.reminders.dailyEnabled, isTrue);
    expect(recovered.reminders.dailyHour, 9);
    expect(recovered.reminders.dailyMinute, 0);
    expect(recovered.reminders.weeklyEnabled, isTrue);
    expect(recovered.reminders.weeklyHour, 23);
    expect(recovered.reminders.weeklyMinute, 0);
    expect(recovered.reminders.weeklyWeekday, DateTime.friday);
    expect(recovered.reminders.followedCategories, {'PLANET'});
  });

  test('controller initializes local-first core with injected retention fakes',
      () async {
    SharedPreferences.setMockInitialValues({});
    final notifications = FakeNotificationGateway();
    final widget = FakeHomeWidgetGateway();
    final controller = AppController(
      notificationService: notifications,
      homeWidgetService: widget,
      entitlementService: buildTestEntitlementService(),
      contentPackManager: buildTestContentPackManager(),
    );
    addTearDown(controller.dispose);

    await controller.initialize();

    expect(controller.loading, isFalse);
    expect(controller.error, isNull);
    expect(controller.catalog, isNotNull);
    expect(controller.catalog!.records.length, greaterThanOrEqualTo(296));
    expect(notifications.initializeCalls, 1);
    expect(notifications.reconcileCalls, greaterThanOrEqualTo(1));
    expect(widget.initializeCalls, 1);
    expect(widget.syncCalls, greaterThanOrEqualTo(1));
  });

  test('favorite mutation persists and reconciles retention projection',
      () async {
    final notifications = FakeNotificationGateway();
    final widget = FakeHomeWidgetGateway();
    final controller = await buildLoadedTestController(
      notifications: notifications,
      widget: widget,
      preferences: const UserPreferences(
        reminders: ReminderPreferences(
          favoriteEnabled: true,
        ),
      ),
    );
    addTearDown(controller.dispose);

    await controller.toggleFavorite(testGlobalObservance.id);

    expect(controller.isFavorite(testGlobalObservance.id), isTrue);
    expect(notifications.reconcileCalls, 1);
    expect(widget.syncCalls, 1);

    final raw = (await SharedPreferences.getInstance())
        .getString('world_days_preferences_v1');
    expect(raw, isNotNull);
    final decoded = jsonDecode(raw!) as Map<String, dynamic>;
    expect(
      (decoded['favoriteIds'] as List).contains(testGlobalObservance.id),
      isTrue,
    );
  });

  test('disabling reminders cannot be overwritten by a stale native plan',
      () async {
    final notifications = _DelayedNotificationGateway();
    final controller = await buildLoadedTestController(
      notifications: notifications,
    );
    addTearDown(controller.dispose);

    final enabling = controller.setDailyReminderEnabled(true);
    await notifications.firstStarted.future;
    final disabling = controller.setDailyReminderEnabled(false);
    // Let the later preference save complete while the first native call is held.
    await Future<void>.delayed(Duration.zero);
    expect(controller.preferences.reminders.dailyEnabled, isFalse);
    try {
      expect(notifications.started, 1);
    } finally {
      notifications.releaseFirst.complete();
      await Future.wait([enabling, disabling]);
    }
    expect(notifications.reconcileCalls, 2);
    expect(notifications.lastPlan, isEmpty);
  });

  test('failed native projection does not prevent later reconciliation',
      () async {
    final notifications = _DelayedNotificationGateway()..failFirst = true;
    final controller = await buildLoadedTestController(
      notifications: notifications,
    );
    addTearDown(controller.dispose);

    final enabling = controller.setDailyReminderEnabled(true);
    final failed = expectLater(enabling, throwsStateError);
    await notifications.firstStarted.future;
    final disabling = controller.setDailyReminderEnabled(false);
    notifications.releaseFirst.complete();
    await failed;
    expect(await disabling, isTrue);
    expect(notifications.started, 2);
    expect(notifications.lastPlan, isEmpty);
  });

  test('permission denial leaves reminder disabled and avoids reconciliation',
      () async {
    final notifications = FakeNotificationGateway(permissionGranted: false);
    final widget = FakeHomeWidgetGateway();
    final controller = await buildLoadedTestController(
      notifications: notifications,
      widget: widget,
    );
    addTearDown(controller.dispose);

    final enabled = await controller.setDailyReminderEnabled(true);

    expect(enabled, isFalse);
    expect(controller.preferences.reminders.dailyEnabled, isFalse);
    expect(notifications.permissionCalls, 1);
    expect(notifications.reconcileCalls, 0);
    expect(widget.syncCalls, 0);
  });

  test('notification and widget taps map to deterministic retention targets',
      () async {
    SharedPreferences.setMockInitialValues({});
    final notifications = FakeNotificationGateway()
      ..initialPayload = 'tab:calendar';
    final widget = FakeHomeWidgetGateway()
      ..initialUri = Uri.parse('worlddays://observance/italy-test-day');
    final controller = AppController(
      notificationService: notifications,
      homeWidgetService: widget,
      entitlementService: buildTestEntitlementService(),
      contentPackManager: buildTestContentPackManager(),
    );
    addTearDown(controller.dispose);

    await controller.initialize();

    final initial = controller.takeRetentionTarget();
    expect(initial?.observanceId, testItalyObservance.id);

    notifications.emitTap('tab:today');
    await Future<void>.delayed(Duration.zero);
    expect(controller.takeRetentionTarget()?.tab, RetentionTab.today);

    widget.emitTap(Uri.parse('worlddays://today'));
    await Future<void>.delayed(Duration.zero);
    expect(controller.takeRetentionTarget()?.tab, RetentionTab.today);
  });

  test('home-widget pin request syncs projection before requesting pin',
      () async {
    final notifications = FakeNotificationGateway();
    final widget = FakeHomeWidgetGateway(pinSupported: true);
    final controller = await buildLoadedTestController(
      notifications: notifications,
      widget: widget,
    );
    addTearDown(controller.dispose);

    final result = await controller.requestHomeWidgetPin();

    expect(result, isTrue);
    expect(widget.syncCalls, 1);
    expect(widget.pinCalls, 1);
  });

  test('market visibility keeps global and national scopes deterministic',
      () async {
    final controller = await buildLoadedTestController(
      preferences: const UserPreferences(marketCode: 'IT'),
    );
    addTearDown(controller.dispose);

    expect(controller.isVisibleForMarket(testGlobalObservance), isTrue);
    expect(controller.isVisibleForMarket(testItalyObservance), isTrue);
    expect(controller.isVisibleForMarket(testSpainObservance), isFalse);

    await controller.setMarket('GLOBAL');

    expect(controller.isVisibleForMarket(testGlobalObservance), isTrue);
    expect(controller.isVisibleForMarket(testItalyObservance), isFalse);
  });
}
