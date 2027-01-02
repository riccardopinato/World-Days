import '../../data/preferences_repository.dart';
import '../../domain/observance.dart';
import '../../domain/local_civil_day.dart';

typedef ObservancesForDate = List<Observance> Function(DateTime date);

class PlannedNotification {
  const PlannedNotification({
    required this.stableId,
    required this.title,
    required this.body,
    required this.when,
    required this.payload,
    this.repeatDaily = false,
  });

  final String stableId;
  final String title;
  final String body;
  final DateTime when;
  final String payload;
  final bool repeatDaily;

  // Native component-matched repeats calculate their next matching time.
  // The initial timestamp can pass while asynchronous reconciliation runs.
  bool canScheduleAt(DateTime now) => repeatDaily || when.isAfter(now);
}

class ReminderPlanBuilder {
  const ReminderPlanBuilder._();

  static List<PlannedNotification> build({
    required ReminderPreferences settings,
    required Set<String> favoriteIds,
    required String localeCode,
    required ObservancesForDate observancesForDate,
    DateTime? now,
  }) {
    final clock = now ?? DateTime.now();
    final start = LocalCivilDay.start(clock);
    final locale = _normalizeLocale(localeCode);
    final copy = _ReminderCopy.forLocale(locale);
    final plan = <PlannedNotification>[];

    if (settings.dailyEnabled) {
      // The native plugin matches time components starting at the next
      // matching time, not the supplied future date. A delayed repeating
      // fallback therefore overlaps one-shot daily titles. Use exactly one
      // ongoing generic reminder; Today resolves the actual date on tap.
      final when = _dailyRepeatAnchor(
        start,
        settings.dailyHour,
        settings.dailyMinute,
        clock,
      );
      plan.add(
        PlannedNotification(
          // Retain the previous repeating ID for native reconciliation.
          stableId: 'daily:rolling-fallback',
          title: copy.dailyGenericTitle,
          body: copy.dailyBody,
          when: when,
          payload: 'tab:today',
          repeatDaily: true,
        ),
      );
    }

    if (settings.weeklyEnabled) {
      var date = start;
      while (date.weekday != settings.weeklyWeekday) {
        date = LocalCivilDay.add(date, 1);
      }
      for (var index = 0; index < 6; index++) {
        final candidate = LocalCivilDay.add(date, index * 7);
        final when = _at(
          candidate,
          settings.weeklyHour,
          settings.weeklyMinute,
        );
        if (!when.isAfter(clock)) continue;
        plan.add(
          PlannedNotification(
            stableId: 'weekly:${_dateKey(candidate)}',
            title: copy.weeklyTitle,
            body: copy.weeklyBody,
            when: when,
            payload: 'tab:calendar',
          ),
        );
      }
    }

    if (settings.favoriteEnabled && favoriteIds.isNotEmpty) {
      final scheduledFavorites = <String>{};
      for (var offset = 0;
          offset <= 366 && scheduledFavorites.length < 12;
          offset++) {
        final date = LocalCivilDay.add(start, offset);
        final records = observancesForDate(date);
        for (final record in records) {
          if (!favoriteIds.contains(record.id) ||
              scheduledFavorites.contains(record.id)) {
            continue;
          }
          final when = _withinOccurrenceDay(
            date,
            settings.dailyHour,
            settings.dailyMinute,
            5,
          );
          if (when == null || !when.isAfter(clock)) continue;
          scheduledFavorites.add(record.id);
          plan.add(
            PlannedNotification(
              stableId: 'favorite:${record.id}:${_dateKey(date)}',
              title: record.titleForLocale(locale),
              body: copy.favoriteBody,
              when: when,
              payload: 'observance:${record.id}',
            ),
          );
          if (scheduledFavorites.length >= 12) break;
        }
      }
    }

    if (settings.categoryEnabled &&
        settings.followedCategories.isNotEmpty) {
      var scheduled = 0;
      for (var offset = 0; offset <= 90 && scheduled < 10; offset++) {
        final date = LocalCivilDay.add(start, offset);
        final records = observancesForDate(date);
        Observance? match;
        String? matchedCategory;
        for (final record in records) {
          for (final category in record.categories) {
            if (settings.followedCategories.contains(category.toUpperCase())) {
              match = record;
              matchedCategory = category.toUpperCase();
              break;
            }
          }
          if (match != null) break;
        }
        if (match == null || matchedCategory == null) continue;
        final when = _withinOccurrenceDay(
          date,
          settings.dailyHour,
          settings.dailyMinute,
          10,
        );
        if (when == null || !when.isAfter(clock)) continue;
        plan.add(
          PlannedNotification(
            stableId: 'category:${_dateKey(date)}:$matchedCategory',
            title: match.titleForLocale(locale),
            body: copy.categoryBody,
            when: when,
            payload: 'observance:${match.id}',
          ),
        );
        scheduled++;
      }
    }

    plan.sort((a, b) => a.when.compareTo(b.when));
    return plan;
  }

  static DateTime _at(DateTime date, int hour, int minute) =>
      LocalCivilDay.at(date, hour, minute);

  // The recurring native request derives the daily wall-clock components
  // from its anchor. On a spring-forward day DateTime can normalize a
  // nonexistent local time to another hour. Never use that shifted hour as
  // the continuing daily rule: find a future representable clock time.
  static DateTime _dailyRepeatAnchor(
    DateTime start,
    int hour,
    int minute,
    DateTime clock,
  ) {
    if (hour < 0 || hour > 23 || minute < 0 || minute > 59) {
      throw ArgumentError('Invalid daily reminder wall-clock time.');
    }
    for (var offset = 0; offset < 8; offset++) {
      final day = LocalCivilDay.add(start, offset);
      final candidate = _at(day, hour, minute);
      if (_dateKey(candidate) == _dateKey(day) &&
          candidate.hour == hour &&
          candidate.minute == minute &&
          candidate.isAfter(clock)) {
        return candidate;
      }
    }
    // Fail before reconciliation can replace the existing native plan.
    // The preference remains unchanged; do not silently select another hour.
    throw StateError('No valid local anchor for daily reminder.');
  }

  // Favorite/category copy says the observance is today. Keep their usual
  // offset, but never let it carry an occurrence's message to the next date.
  static DateTime? _withinOccurrenceDay(
    DateTime date,
    int hour,
    int minute,
    int offsetMinutes,
  ) {
    final dayKey = _dateKey(date);
    final base = _at(date, hour, minute);
    final candidate = base.add(Duration(minutes: offsetMinutes));
    if (_dateKey(candidate) == dayKey) return candidate;

    // The last minute before next civil midnight handles clock changes.
    // Fail closed if normalization would move it outside the intended date
    // or earlier than the user's base time.
    final lastMinute =
        LocalCivilDay.nextMidnight(date).subtract(const Duration(minutes: 1));
    return _dateKey(lastMinute) == dayKey && !lastMinute.isBefore(base)
        ? lastMinute
        : null;
  }

  static String _dateKey(DateTime date) => LocalCivilDay.key(date);

  static String _normalizeLocale(String value) {
    final normalized = value.toLowerCase().split(RegExp('[-_]')).first;
    const supported = {'en', 'it', 'es', 'fr', 'de', 'pt'};
    return supported.contains(normalized) ? normalized : 'en';
  }
}

class _ReminderCopy {
  const _ReminderCopy({
    required this.dailyGenericTitle,
    required this.dailyBody,
    required this.weeklyTitle,
    required this.weeklyBody,
    required this.favoriteBody,
    required this.categoryBody,
  });

  final String dailyGenericTitle;
  final String dailyBody;
  final String weeklyTitle;
  final String weeklyBody;
  final String favoriteBody;
  final String categoryBody;

  static _ReminderCopy forLocale(String locale) => switch (locale) {
        'it' => const _ReminderCopy(
            dailyGenericTitle: 'World Days di oggi',
            dailyBody: 'Apri World Days e scopri cosa si celebra oggi.',
            weeklyTitle: 'La tua settimana World Days',
            weeklyBody: 'Scopri le ricorrenze dei prossimi sette giorni.',
            favoriteBody: 'Oggi ricorre una giornata che hai salvato.',
            categoryBody: 'Oggi c’è una ricorrenza in una categoria che segui.',
          ),
        'es' => const _ReminderCopy(
            dailyGenericTitle: 'World Days de hoy',
            dailyBody: 'Abre World Days y descubre qué se celebra hoy.',
            weeklyTitle: 'Tu semana en World Days',
            weeklyBody: 'Descubre las conmemoraciones de los próximos siete días.',
            favoriteBody: 'Hoy se celebra un día que guardaste.',
            categoryBody: 'Hoy hay una conmemoración en una categoría que sigues.',
          ),
        'fr' => const _ReminderCopy(
            dailyGenericTitle: 'World Days aujourd’hui',
            dailyBody: 'Ouvrez World Days et découvrez ce qui est célébré aujourd’hui.',
            weeklyTitle: 'Votre semaine World Days',
            weeklyBody: 'Découvrez les journées des sept prochains jours.',
            favoriteBody: 'Une journée que vous avez enregistrée a lieu aujourd’hui.',
            categoryBody: 'Une catégorie que vous suivez a une journée à découvrir aujourd’hui.',
          ),
        'de' => const _ReminderCopy(
            dailyGenericTitle: 'World Days heute',
            dailyBody: 'Öffne World Days und entdecke, was heute begangen wird.',
            weeklyTitle: 'Deine World-Days-Woche',
            weeklyBody: 'Entdecke die Gedenk- und Aktionstage der nächsten sieben Tage.',
            favoriteBody: 'Heute findet ein von dir gespeicherter Tag statt.',
            categoryBody: 'Heute gibt es einen Tag in einer Kategorie, der du folgst.',
          ),
        'pt' => const _ReminderCopy(
            dailyGenericTitle: 'World Days de hoje',
            dailyBody: 'Abra o World Days e descubra o que se celebra hoje.',
            weeklyTitle: 'A sua semana World Days',
            weeklyBody: 'Descubra as datas dos próximos sete dias.',
            favoriteBody: 'Hoje celebra-se um dia que guardou.',
            categoryBody: 'Hoje há uma data numa categoria que segue.',
          ),
        _ => const _ReminderCopy(
            dailyGenericTitle: 'World Days today',
            dailyBody: 'Open World Days to discover what is observed today.',
            weeklyTitle: 'Your World Days week',
            weeklyBody: 'See the observances coming in the next seven days.',
            favoriteBody: 'A day you saved is observed today.',
            categoryBody: 'A category you follow has something to discover today.',
          ),
      };
}
