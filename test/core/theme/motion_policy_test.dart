import 'package:flutter_test/flutter_test.dart';
import 'package:world_days/core/theme/motion_policy.dart';

void main() {
  const token = Duration(milliseconds: 180);
  for (final (disableAnimations, reduceMotion) in [
    (true, false),
    (false, true),
    (true, true),
  ]) {
    test('reduces selection motion for $disableAnimations/$reduceMotion', () {
      expect(
        selectionMotionDuration(
          disableAnimations: disableAnimations,
          reduceMotion: reduceMotion,
        ),
        Duration.zero,
      );
      expect(
        selectionMotionDuration(
          disableAnimations: disableAnimations,
          reduceMotion: reduceMotion,
          normalDuration: token,
        ),
        Duration.zero,
      );
    });
  }
  test('normal motion preserves explicit token or framework default', () {
    expect(
      selectionMotionDuration(disableAnimations: false, reduceMotion: false),
      isNull,
    );
    expect(
      selectionMotionDuration(
        disableAnimations: false,
        reduceMotion: false,
        normalDuration: token,
      ),
      token,
    );
  });
}
