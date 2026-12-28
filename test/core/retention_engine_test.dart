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

    expect(plan.where((item) => item.stableId.startsWith('daily:')), hasLength(22));
    expect(plan.where((item) => item.stableId.startsWith('weekly:')), hasLength(6));
    expect(plan.where((item) => item.stableId.startsWith('favorite:')), hasLength(1));
    expect(plan.where((item) => item.stableId.startsWith('category:')), hasLength(10));
    expect(plan.length, 39);
    expect(plan.length, lessThan(50));
    expect(plan.map((item) => item.stableId).toSet(), hasLength(plan.length));
    expect(plan.every((item) => item.when.isAfter(now)), isTrue);
    final rollingFallback = plan.singleWhere(
      (item) => item.stableId == 'daily:rolling-fallback',
    );
    expect(rollingFallback.repeatDaily, isTrue);
    expect(rollingFallback.payload, 'tab:today');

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
      final daily = plan.where((item) =>
          item.stableId.startsWith('daily:') &&
          item.stableId != 'daily:rolling-fallback').toList();
      expect(daily, hasLength(21));
      expect(daily.map((item) => item.stableId).toSet(), hasLength(21));
      expect(daily.every((item) => item.when.hour == 9), isTrue);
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
