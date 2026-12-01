import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:world_days/core/theme/app_theme.dart';
import 'package:world_days/core/theme/world_days_2027_tokens.dart';
import 'package:world_days/core/widgets/editorial_section_heading.dart';

void main() {
  test('2027 Daily Editorial Color retains violet and minimum target', () {
    expect(AppTheme.seed, const Color(0xFF6C5CE7));
    expect(AppTheme.light().useMaterial3, isTrue);
    expect(AppTheme.dark().useMaterial3, isTrue);
    expect(WorldDays2027Tokens.minimumTarget, greaterThanOrEqualTo(48));
    expect(WorldDays2027Tokens.cardRadius, 24);
  });

  for (final brightness in [Brightness.light, Brightness.dark]) {
    testWidgets('2027 editorial section heading renders on 360dp in $brightness',
        (tester) async {
      tester.view.physicalSize = const Size(360, 800);
      tester.view.devicePixelRatio = 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      await tester.pumpWidget(
        MaterialApp(
          theme: brightness == Brightness.light
              ? AppTheme.light()
              : AppTheme.dark(),
          home: const Scaffold(
            body: SafeArea(
              child: EditorialSectionHeading(
                title: 'Racconti del mondo',
                trailing: Text('1.001'),
              ),
            ),
          ),
        ),
      );
      expect(find.text('Racconti del mondo'), findsOneWidget);
      expect(find.text('1.001'), findsOneWidget);
      expect(tester.takeException(), isNull);
    });
  }
}
