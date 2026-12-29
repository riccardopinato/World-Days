import 'notification_health.dart';
import 'reminder_plan.dart';

enum ReminderProjectionResult { applied, deferred, failed }

/// Replace the native projection only when delivery is ready, and report
/// whether every still-relevant item was actually scheduled.
Future<ReminderProjectionResult> applyReminderProjection({
  required Iterable<PlannedNotification> plan,
  required Future<bool> Function() deliveryReady,
  required Future<void> Function() cancel,
  required Future<bool> Function(PlannedNotification) schedule,
  required DateTime Function() now,
}) async {
  try {
    final pending = plan.where((item) => item.canScheduleAt(now())).toList();
    // An empty plan intentionally removes existing reminders even if delivery
    // permission is denied. A nonempty unavailable plan must not erase them.
    if (pending.isNotEmpty && !await deliveryReady()) {
      return ReminderProjectionResult.deferred;
    }
    await cancel();
    var complete = true;
    for (final item in pending) {
      if (!item.canScheduleAt(now())) continue;
      if (!await schedule(item) && item.canScheduleAt(now())) {
        complete = false;
      }
    }
    return complete
        ? ReminderProjectionResult.applied
        : ReminderProjectionResult.failed;
  } catch (_) {
    return ReminderProjectionResult.failed;
  }
}

abstract interface class NotificationGateway {
  bool get supported;

  Stream<String> get notificationTapStream;

  String? takeInitialPayload();

  Future<void> initialize({bool force = false});

  /// Refresh the native scheduling location and report its identifier.
  /// Null means the current native location could not be established.
  Future<String?> refreshLocalTimezone();

  Future<bool> requestPermissions();

  Future<NotificationHealth> health();

  Future<void> openSystemSettings();

  Future<ReminderProjectionResult> reconcile(
    Iterable<PlannedNotification> plan,
  );

  Future<LocalNotificationDiagnostic> runLocalDiagnostic({
    required String immediateTitle,
    required String immediateBody,
    required String scheduledTitle,
    required String scheduledBody,
    Duration scheduledDelay = const Duration(seconds: 12),
  });

  void dispose();
}
