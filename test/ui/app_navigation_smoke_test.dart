import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:world_days/app/world_days_app.dart';

import '../support/world_days_test_support.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('phone shell navigates all five destinations without exceptions',
      (tester) async {
    tester.view.physicalSize = const Size(390, 844);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    final controller = await buildLoadedTestController();
    addTearDown(controller.dispose);

    await tester.pumpWidget(WorldDaysApp(controller: controller));
    await tester.pumpAndSettle();

    final focusGroup = tester.widget<FocusTraversalGroup>(
      find.byKey(const ValueKey<String>('standard-navigation-focus-group')),
    );
    expect(focusGroup.policy, isA<WidgetOrderTraversalPolicy>());

    for (final label in ['Today', 'Calendar', 'Discover', 'Saved', 'Settings']) {
      await tester.tap(find.text(label).last);
      await tester.pumpAndSettle();
      expect(find.text(label), findsWidgets);
      expect(tester.takeException(), isNull);
    }
  });

  testWidgets('app shell survives small phone large text and exposes nav labels',
      (tester) async {
    tester.view.physicalSize = const Size(360, 800);
    tester.view.devicePixelRatio = 1;
    tester.platformDispatcher.textScaleFactorTestValue = 2;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);

    final controller = await buildLoadedTestController();
    addTearDown(controller.dispose);

    await tester.pumpWidget(WorldDaysApp(controller: controller));
    await tester.pumpAndSettle();

    expect(find.byType(NavigationBar), findsNothing);
    for (final label in ['Today', 'Calendar', 'Discover', 'Saved', 'Settings']) {
      final tooltip = find.byTooltip(label);
      expect(tooltip, findsOneWidget);

      final touchTarget = find.descendant(
        of: tooltip,
        matching: find.byType(InkResponse),
      );
      expect(touchTarget, findsOneWidget);
      final size = tester.getSize(touchTarget);
      expect(size.width, greaterThanOrEqualTo(48));
      expect(size.height, greaterThanOrEqualTo(48));
    }

    final compactNavGroup = find.ancestor(
      of: find.byTooltip('Today'),
      matching: find.byWidgetPredicate(
        (widget) =>
            widget is FocusTraversalGroup &&
            widget.policy is OrderedTraversalPolicy,
      ),
    );
    expect(compactNavGroup, findsOneWidget);

    final focusOrders = tester
        .widgetList<FocusTraversalOrder>(
          find.descendant(
            of: compactNavGroup,
            matching: find.byType(FocusTraversalOrder),
          ),
        )
        .map((widget) => (widget.order as NumericFocusOrder).order)
        .toList();
    expect(focusOrders, <double>[0, 1, 2, 3, 4]);

    final largeTextException = tester.takeException();
    if (largeTextException != null) {
      debugDumpRenderTree();
    }
    expect(largeTextException, isNull);
  });

  for (final compact in [false, true]) {
    testWidgets('navigation selection respects platform reduced motion (compact: $compact)',
        (tester) async {
      tester.view.physicalSize = const Size(390, 844);
      tester.view.devicePixelRatio = 1;
      tester.platformDispatcher.textScaleFactorTestValue = compact ? 2 : 1;
      addTearDown(tester.view.resetPhysicalSize);
      addTearDown(tester.view.resetDevicePixelRatio);
      addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
      addTearDown(tester.platformDispatcher.clearAccessibilityFeaturesTestValue);
      final controller = await buildLoadedTestController();
      addTearDown(controller.dispose);

      await tester.pumpWidget(WorldDaysApp(controller: controller));
      await tester.pumpAndSettle();
      Duration? duration() {
        if (!compact) {
          return tester.widget<NavigationBar>(find.byType(NavigationBar)).animationDuration;
        }
        final animation = find.descendant(
          of: find.byTooltip('Calendar'),
          matching: find.byType(AnimatedContainer),
        );
        return tester.widget<AnimatedContainer>(animation).duration;
      }

      expect(duration(), compact ? const Duration(milliseconds: 180) : isNull);
      for (final features in [
        const FakeAccessibilityFeatures(disableAnimations: true),
        const FakeAccessibilityFeatures(reduceMotion: true),
        const FakeAccessibilityFeatures(disableAnimations: true, reduceMotion: true),
      ]) {
        tester.platformDispatcher.accessibilityFeaturesTestValue = features;
        await tester.pump();
        expect(duration(), Duration.zero);
      }
      await tester.tap(compact ? find.byTooltip('Calendar') : find.text('Calendar').last);
      await tester.pumpAndSettle();
      expect(find.text('Calendar'), findsWidgets);
      expect(tester.takeException(), isNull);
      final grid = tester.widget<GridView>(find.byType(GridView));
      final gridDelegate = grid.gridDelegate as SliverGridDelegateWithFixedCrossAxisCount;
      if (compact) {
        expect(gridDelegate.mainAxisExtent, greaterThan(48));
        // A two-digit day remains visible and selectable at the same text scale.
        final targetDay = DateTime.now().day == 28 ? '27' : '28';
        final day = find.descendant(
          of: find.byType(GridView),
          matching: find.text(targetDay),
        );
        final selectedDay = find.ancestor(
          of: day,
          matching: find.byWidgetPredicate((widget) =>
              widget is Semantics &&
              widget.properties.button == true &&
              widget.properties.selected == true),
        );
        expect(day, findsOneWidget);
        expect(selectedDay, findsNothing);
        await tester.ensureVisible(day);
        await tester.pumpAndSettle();
        // Calendar's shrink-wrapped grid is inside the outer scrolling list.
        // If ensureVisible leaves the day clipped by that viewport, move the
        // actual list a bounded number of times before requiring a real hit.
        final calendarList = find.ancestor(
          of: day,
          matching: find.byType(ListView),
        );
        expect(calendarList, findsOneWidget);
        for (var attempt = 0;
            attempt < 8 && day.hitTestable().evaluate().isEmpty;
            attempt++) {
          final delta = tester.getCenter(day).dy >
                  tester.getCenter(calendarList).dy
              ? -140.0
              : 140.0;
          await tester.drag(calendarList, Offset(0, delta));
          await tester.pumpAndSettle();
        }
        expect(day.hitTestable(), findsOneWidget);
        await tester.tap(day.hitTestable());
        await tester.pumpAndSettle();
        expect(tester.takeException(), isNull);
        expect(selectedDay, findsOneWidget);
      } else {
        expect(gridDelegate.mainAxisExtent, 48);
      }

      tester.platformDispatcher.accessibilityFeaturesTestValue =
          const FakeAccessibilityFeatures();
      await tester.pumpAndSettle();
      expect(duration(), compact ? const Duration(milliseconds: 180) : isNull);
    });
  }

  testWidgets('wide shell switches to NavigationRail', (tester) async {
    tester.view.physicalSize = const Size(1200, 900);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    final controller = await buildLoadedTestController();
    addTearDown(controller.dispose);

    await tester.pumpWidget(WorldDaysApp(controller: controller));
    await tester.pumpAndSettle();

    expect(find.byType(NavigationRail), findsOneWidget);
    expect(find.byType(NavigationBar), findsNothing);
    final focusGroup = tester.widget<FocusTraversalGroup>(
      find.byKey(const ValueKey<String>('standard-navigation-focus-group')),
    );
    expect(focusGroup.policy, isA<WidgetOrderTraversalPolicy>());
    expect(tester.takeException(), isNull);
  });

  testWidgets('calendar day cells expose button semantics', (tester) async {
    final controller = await buildLoadedTestController();
    addTearDown(controller.dispose);

    await tester.pumpWidget(WorldDaysApp(controller: controller));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Calendar').last);
    await tester.pumpAndSettle();

    final todayLabel = DateTime.now().day.toString();
    final semantics = tester.getSemantics(find.text(todayLabel).first);
    expect(semantics.flagsCollection.isButton, isTrue);
  });
}
