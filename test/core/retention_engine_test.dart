import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:world_days/core/notifications/reminder_plan.dart';
import 'package:world_days/core/retention/retention_target.dart';
import 'package:world_days/core/widget/world_days_home_widget_service.dart';
import 'package:world_days/data/preferences_repository.dart';
import 'package:world_days/domain/observance.dart';

const _authority = ObservanceAuthority(
  name: 'Test Authority',
  type: 'TEST',
  officiality: 'POPULAR',
);

const _planet = Observance(
  id: 'planet-day',
  title: 'Planet Day',
  periodKind: 'DAY',
  scope: 'GLOBAL',
  countries: [],
  regions: [],
  authority: _authority,
  sources: [],
  rules: [],
  aliases: [],
  categories: ['PLANET'],
  localizedTitles: {
    'it': 'Giornata del pianeta',
  },
  visualKey: 'planet',
);

const _health = Observance(
  id: 'health-day',
  title: 'Health Day',
  periodKind: 'DAY',
  scope: 'GLOBAL',
  countries: [],
  regions: [],
  authority: _authority,
  sources: [],
  rules: [],
  aliases: [],
  categories: ['HEALTH'],
  localizedTitles: {
    'it': 'Giornata della salute',
  },
  visualKey: 'health',
);

void main() {
  test('reminder preferences remain backward compatible and bounded', () {
    final preferences = ReminderPreferences.fromJson({
      'dailyEnabled': true,
      'dailyHour': 99,
      'dailyMinute': -8,
      'weeklyWeekday': 12,
      'favoriteEnabled': true,
      'followedVisualKeys': ['planet', 'health'],
    });

    expect(preferences.dailyEnabled, isTrue);
    expect(preferences.dailyHour, 23);
    expect(preferences.dailyMinute, 0);
    expect(preferences.weeklyWeekday, DateTime.sunday);
    expect(preferences.favoriteEnabled, isTrue);
    expect(preferences.followedCategories, {'PLANET', 'HEALTH'});

    final roundTrip = ReminderPreferences.fromJson(preferences.toJson());
    expect(roundTrip.toJson(), preferences.toJson());
  });

  test('retention target parses notification payloads and widget URIs', () {
    expect(
      RetentionTarget.fromPayload('tab:today')?.tab,
      RetentionTab.today,
    );
    expect(
      RetentionTarget.fromPayload('tab:calendar')?.tab,
      RetentionTab.calendar,
    );
    expect(
      RetentionTarget.fromPayload('observance:planet-day')?.observanceId,
      'planet-day',
    );
    expect(
      RetentionTarget.fromWidgetUri(
        Uri.parse('worlddays://observance/planet-day'),
      )?.observanceId,
      'planet-day',
    );
    expect(
      RetentionTarget.fromWidgetUri(
        Uri.parse('worlddays://today'),
      )?.tab,
      RetentionTab.today,
    );
    expect(RetentionTarget.fromPayload('unknown'), isNull);
  });

  test('reminder plan is finite, stable and localized', () {
    final now = DateTime(2026, 10, 14, 8);
    final settings = const ReminderPreferences(
      dailyEnabled: true,
      dailyHour: 9,
      dailyMinute: 0,
      weeklyEnabled: true,
      weeklyWeekday: DateTime.sunday,
      weeklyHour: 18,
      weeklyMinute: 0,
      favoriteEnabled: true,
      categoryEnabled: true,
      followedCategories: {'PLANET'},
    );

    List<Observance> recordsForDate(DateTime date) {
      if (date.year == 2026 && date.month == 10 && date.day == 15) {
        return const [_planet];
      }
      if (date.weekday == DateTime.monday) {
        return const [_planet];
      }
      if (date.year == 2026 && date.month == 10 && date.day == 16) {
        return const [_health];
      }
      return const [];
    }

    final plan = ReminderPlanBuilder.build(
      settings: settings,
      favoriteIds: const {'planet-day'},
      localeCode: 'it',
      observancesForDate: recordsForDate,
      now: now,
    );

    expect(plan.where((item) => item.stableId.startsWith('daily:')), hasLength(1));
    expect(plan.where((item) => item.stableId.startsWith('weekly:')), hasLength(6));
    expect(plan.where((item) => item.stableId.startsWith('favorite:')), hasLength(1));
    expect(plan.where((item) => item.stableId.startsWith('category:')), hasLength(10));
    expect(plan.length, 18);
    expect(plan.length, lessThan(50));
    expect(plan.map((item) => item.stableId).toSet(), hasLength(plan.length));
    expect(plan.every((item) => item.when.isAfter(now)), isTrue);
    final dailyReminder = plan.singleWhere(
      (item) => item.stableId == 'daily:rolling-fallback',
    );
    expect(dailyReminder.repeatDaily, isTrue);
    expect(dailyReminder.payload, 'tab:today');
    expect(dailyReminder.title, 'World Days di oggi');
    expect(dailyReminder.when, DateTime(2026, 10, 14, 9));

    final favorite = plan.singleWhere(
      (item) => item.stableId.startsWith('favorite:'),
    );
    expect(favorite.title, 'Giornata del pianeta');
    expect(favorite.payload, 'observance:planet-day');
    expect(favorite.when, DateTime(2026, 10, 15, 9, 5));
    expect(
      plan.singleWhere((item) =>
          item.stableId == 'category:2026-10-15:PLANET').when,
      DateTime(2026, 10, 15, 9, 10),
    );
  });

  test('daily reminder has one stable native repeat and no rich one-shots', () {
    const settings = ReminderPreferences(dailyEnabled: true, dailyHour: 9);
    for (final (now, expected) in [
      (DateTime(2026, 12, 31, 8), DateTime(2026, 12, 31, 9)),
      (DateTime(2026, 12, 31, 9), DateTime(2027, 1, 1, 9)),
      (DateTime(2026, 12, 31, 10), DateTime(2027, 1, 1, 9)),
    ]) {
      // The pinned plugin's matchDateTimeComponents.time starts at the next
      // matching wall-clock time, regardless of a later supplied date.
      // Scheduling a second daily item would overlap this recurring request.
      final plan = ReminderPlanBuilder.build(
        settings: settings,
        favoriteIds: const {},
        localeCode: 'it',
        observancesForDate: (_) => const [_planet],
        now: now,
      );
      expect(plan, hasLength(1));
      final reminder = plan.single;
      expect(reminder.stableId, 'daily:rolling-fallback');
      expect(reminder.repeatDaily, isTrue);
      expect(reminder.when, expected);
      expect(reminder.title, 'World Days di oggi');
      expect(reminder.payload, 'tab:today');
      expect(RetentionTarget.fromPayload(reminder.payload)?.tab,
          RetentionTab.today);
    }
    expect(
      ReminderPlanBuilder.build(
        settings: const ReminderPreferences(),
        favoriteIds: const {},
        localeCode: 'it',
        observancesForDate: (_) => const [_planet],
        now: DateTime(2026, 12, 31, 8),
      ),
      isEmpty,
    );
  });

  test('daily repeat anchor keeps selected clock across spring gap', () {
    const settings = ReminderPreferences(
      dailyEnabled: true,
      dailyHour: 2,
      dailyMinute: 30,
    );
    final gapDay = DateTime(2026, 3, 29, 2, 30);
    final gapNormalized = gapDay.hour != 2 || gapDay.minute != 30;
    if (Platform.environment['TZ'] == 'Europe/Rome') {
      expect(gapNormalized, isTrue);
    }
    final expected = DateTime(2026, 3, gapNormalized ? 30 : 29, 2, 30);
    // Previous evening and the morning before the gap both need a valid
    // recurring anchor. Neither may establish a shifted recurring hour.
    for (final now in [
      DateTime(2026, 3, 28, 23),
      DateTime(2026, 3, 29, 0, 30),
    ]) {
      final plan = ReminderPlanBuilder.build(
        settings: settings,
        favoriteIds: const {},
        localeCode: 'it',
        observancesForDate: (_) => const [],
        now: now,
      );
      expect(plan, hasLength(1));
      expect(plan.single.when, expected);
      expect(plan.single.when.hour, 2);
      expect(plan.single.when.minute, 30);
      expect(plan.single.repeatDaily, isTrue);
      expect(plan.single.stableId, 'daily:rolling-fallback');
      expect(plan.single.payload, 'tab:today');
    }
  });

  test('daily repeat uses one anchor after fall-back or an elapsed time', () {
    const settings = ReminderPreferences(
      dailyEnabled: true,
      dailyHour: 2,
      dailyMinute: 30,
    );
    for (final (now, expectedDay) in [
      (DateTime(2026, 10, 25), 25),
      (DateTime(2026, 10, 25, 4), 26),
      (DateTime(2026, 10, 26, 2, 30), 27),
    ]) {
      final plan = ReminderPlanBuilder.build(
        settings: settings,
        favoriteIds: const {},
        localeCode: 'en',
        observancesForDate: (_) => const [],
        now: now,
      );
      expect(plan, hasLength(1));
      expect(plan.single.repeatDaily, isTrue);
      expect(plan.single.stableId, 'daily:rolling-fallback');
      expect(plan.single.when.day, expectedDay);
      expect(plan.single.when.hour, 2);
      expect(plan.single.when.minute, 30);
      expect(plan.single.when.isAfter(now), isTrue);
    }
  });

  test('invalid daily anchor input fails instead of shifting the repeat', () {
    expect(
      () => ReminderPlanBuilder.build(
        settings: const ReminderPreferences(
          dailyEnabled: true,
          dailyHour: 24,
        ),
        favoriteIds: const {},
        localeCode: 'en',
        observancesForDate: (_) => const [],
        now: DateTime(2026, 3, 29),
      ),
      throwsArgumentError,
    );
  });

  test('expired initial daily time stays eligible for a recurring request', () {
    final when = DateTime(2026, 12, 31, 9);
    final recurring = ReminderPlanBuilder.build(
      settings: const ReminderPreferences(dailyEnabled: true, dailyHour: 9),
      favoriteIds: const {},
      localeCode: 'en',
      observancesForDate: (_) => const [],
      now: when.subtract(const Duration(minutes: 1)),
    ).single;
    final oneShot = PlannedNotification(
      stableId: 'favorite:planet-day:2026-12-31',
      title: 'Planet Day',
      body: 'Today',
      when: when,
      payload: 'observance:planet-day',
    );
    final before = when.subtract(const Duration(milliseconds: 1));
    final after = when.add(const Duration(milliseconds: 1));
    expect(recurring.when, when);
    expect(recurring.canScheduleAt(before), isTrue);
    expect(recurring.canScheduleAt(when), isTrue);
    expect(recurring.canScheduleAt(after), isTrue);
    expect(recurring.canScheduleAt(DateTime(2027, 1, 1, 9)), isTrue);
    expect(oneShot.canScheduleAt(before), isTrue);
    expect(oneShot.canScheduleAt(when), isFalse);
    expect(oneShot.canScheduleAt(after), isFalse);
  });

  test('favorite and category reminder offsets stay on the occurrence date',
      () {
    for (final date in [
      DateTime(2026, 3, 29),
      DateTime(2026, 10, 25),
      DateTime(2026, 12, 31),
      DateTime(2028, 2, 29),
    ]) {
      for (final minute in [48, 49, 50, 54, 55, 58, 59]) {
        final plan = ReminderPlanBuilder.build(
          settings: ReminderPreferences(
            dailyHour: 23,
            dailyMinute: minute,
            favoriteEnabled: true,
            categoryEnabled: true,
            followedCategories: const {'PLANET'},
          ),
          favoriteIds: const {'planet-day'},
          localeCode: 'it',
          observancesForDate: (day) =>
              day.year == date.year &&
                      day.month == date.month &&
                      day.day == date.day
                  ? const [_planet]
                  : const [],
          now: DateTime(date.year, date.month, date.day, 8),
        );
        expect(plan, hasLength(2));
        final favorite = plan.singleWhere(
          (item) => item.stableId.startsWith('favorite:'),
        );
        final category = plan.singleWhere(
          (item) => item.stableId.startsWith('category:'),
        );
        expect(
          favorite.when,
          DateTime(date.year, date.month, date.day, 23,
              (minute + 5).clamp(0, 59).toInt()),
        );
        expect(
          category.when,
          DateTime(date.year, date.month, date.day, 23,
              (minute + 10).clamp(0, 59).toInt()),
        );
        expect(favorite.payload, 'observance:planet-day');
        expect(category.payload, 'observance:planet-day');
      }
    }
  });

  test('ordinary elapsed offsets are preserved across local clock changes',
      () {
    for (final base in [
      DateTime(2026, 3, 29, 1, 58),
      DateTime(2026, 10, 25, 2, 58),
    ]) {
      final plan = ReminderPlanBuilder.build(
        settings: ReminderPreferences(
          dailyHour: base.hour,
          dailyMinute: base.minute,
          favoriteEnabled: true,
          categoryEnabled: true,
          followedCategories: const {'PLANET'},
        ),
        favoriteIds: const {'planet-day'},
        localeCode: 'it',
        observancesForDate: (day) =>
            day.year == base.year &&
                    day.month == base.month &&
                    day.day == base.day
                ? const [_planet]
                : const [],
        now: DateTime(base.year, base.month, base.day),
      );
      expect(plan, hasLength(2));
      expect(
        plan.singleWhere((item) => item.stableId.startsWith('favorite:')).when,
        base.add(const Duration(minutes: 5)),
      );
      expect(
        plan.singleWhere((item) => item.stableId.startsWith('category:')).when,
        base.add(const Duration(minutes: 10)),
      );
    }
  });

  test('late occurrence reminders never roll a stale today into January',
      () {
    List<Observance> records(DateTime day) =>
        day.year == 2026 && day.month == 12 && day.day == 31
            ? const [_planet]
            : const [];

    List<PlannedNotification> plan(DateTime now) =>
        ReminderPlanBuilder.build(
          settings: const ReminderPreferences(
            dailyHour: 23,
            dailyMinute: 58,
            favoriteEnabled: true,
            categoryEnabled: true,
            followedCategories: {'PLANET'},
          ),
          favoriteIds: const {'planet-day'},
          localeCode: 'it',
          observancesForDate: records,
          now: now,
        );

    final before = plan(DateTime(2026, 12, 31, 23, 58));
    expect(before, hasLength(2));
    expect(before.map((item) => item.stableId).toSet(), {
      'favorite:planet-day:2026-12-31',
      'category:2026-12-31:PLANET',
    });
    expect(
      before.every((item) => item.when == DateTime(2026, 12, 31, 23, 59)),
      isTrue,
    );
    expect(plan(DateTime(2026, 12, 31, 23, 59)), isEmpty);
  });

  test('home widget projection carries localized offline schedule', () {
    final projection = WorldDaysWidgetProjection.build(
      localeCode: 'it',
      now: DateTime(2026, 10, 15, 12),
      days: 2,
      observancesForDate: (date) => date.day == 15
          ? const [_planet]
          : const [],
    );

    expect(projection.keys, ['2026-10-15', '2026-10-16']);
    expect(projection['2026-10-15']?['title'], 'Giornata del pianeta');
    expect(projection['2026-10-15']?['id'], 'planet-day');
    expect(
      projection['2026-10-16']?['title'],
      'Nessuna ricorrenza verificata',
    );
  });

  test('daily and weekly reminder IDs remain unique across DST', () {
    for (final start in [
      DateTime(2026, 3, 28, 8),
      DateTime(2026, 10, 24, 8),
    ]) {
      final plan = ReminderPlanBuilder.build(
        settings: const ReminderPreferences(
          dailyEnabled: true, dailyHour: 9, weeklyEnabled: true,
          weeklyWeekday: DateTime.monday, weeklyHour: 10,
        ),
        favoriteIds: const {},
        localeCode: 'en',
        observancesForDate: (_) => const [],
        now: start,
      );
      final daily = plan
          .where((item) => item.stableId.startsWith('daily:'))
          .toList();
      expect(daily, hasLength(1));
      expect(daily.single.stableId, 'daily:rolling-fallback');
      expect(daily.single.repeatDaily, isTrue);
      expect(daily.single.payload, 'tab:today');
      expect(daily.single.when.hour, 9);
      final weekly = plan.where((item) =>
          item.stableId.startsWith('weekly:')).toList();
      expect(weekly, hasLength(6));
      expect(weekly.map((item) => item.stableId).toSet(), hasLength(6));
    }
  });

  test('widget projection crosses DST and new year without duplicate days', () {
    for (final sample in [
      (DateTime(2026, 3, 28),
        ['2026-03-28', '2026-03-29', '2026-03-30', '2026-03-31']),
      (DateTime(2026, 10, 24),
        ['2026-10-24', '2026-10-25', '2026-10-26', '2026-10-27']),
      (DateTime(2026, 12, 30),
        ['2026-12-30', '2026-12-31', '2027-01-01', '2027-01-02']),
    ]) {
      final projection = WorldDaysWidgetProjection.build(
        localeCode: 'en', now: sample.$1, days: 4,
        observancesForDate: (_) => const [],
      );
      expect(projection.keys.toList(), sample.$2);
    }
  });
}
