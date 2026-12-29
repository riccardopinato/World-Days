import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';

import '../core/monetization/adaptive_banner_slot.dart';
import '../core/retention/retention_target.dart';
import '../core/theme/app_theme.dart';
import '../core/theme/motion_policy.dart';
import '../core/theme/world_days_2027_tokens.dart';
import '../features/calendar/calendar_page.dart';
import '../features/detail/observance_detail_page.dart';
import '../features/discover/discover_page.dart';
import '../features/saved/saved_page.dart';
import '../features/settings/settings_page.dart';
import '../features/today/today_page.dart';
import '../domain/local_civil_day.dart';
import '../l10n/app_localizations.dart';
import 'app_controller.dart';

class WorldDaysApp extends StatelessWidget {
  const WorldDaysApp({super.key, required this.controller});
  final AppController controller;

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: controller,
      builder: (context, _) {
        return MaterialApp(
          debugShowCheckedModeBanner: false,
          title: 'World Days',
          theme: AppTheme.light(),
          darkTheme: AppTheme.dark(),
          themeMode: controller.preferences.themeMode,
          locale: controller.preferences.localeCode == null
              ? null
              : Locale(controller.preferences.localeCode!),
          localizationsDelegates: const [
            AppLocalizations.delegate,
            GlobalMaterialLocalizations.delegate,
            GlobalWidgetsLocalizations.delegate,
            GlobalCupertinoLocalizations.delegate,
          ],
          supportedLocales: AppLocalizations.supportedLocales,
          home: _Root(controller: controller),
        );
      },
    );
  }
}

class _Root extends StatelessWidget {
  const _Root({required this.controller});
  final AppController controller;

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    if (controller.loading) {
      return const Scaffold(body: Center(child: CircularProgressIndicator()));
    }
    if (controller.error != null || controller.catalog == null) {
      return Scaffold(
        body: SafeArea(
          child: Center(
            child: Padding(
              padding: const EdgeInsets.all(24),
              child: ConstrainedBox(
                constraints: const BoxConstraints(maxWidth: 520),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    const Icon(Icons.error_outline_rounded, size: 48),
                    const SizedBox(height: 16),
                    Text(
                      l10n.catalogLoadFailed,
                      textAlign: TextAlign.center,
                      style: Theme.of(context).textTheme.titleMedium,
                    ),
                    const SizedBox(height: 8),
                    SelectableText(
                      '${controller.error ?? 'catalog_unavailable'}',
                      textAlign: TextAlign.center,
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                    const SizedBox(height: 16),
                    FilledButton.icon(
                      onPressed: controller.reload,
                      icon: const Icon(Icons.refresh_rounded),
                      label: Text(l10n.retry),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      );
    }
    return _AppShell(controller: controller);
  }
}

class _AppShell extends StatefulWidget {
  const _AppShell({required this.controller});
  final AppController controller;

  @override
  State<_AppShell> createState() => _AppShellState();
}

class _AppShellState extends State<_AppShell> with WidgetsBindingObserver {
  var index = 0;
  var _navigationScheduled = false;
  Timer? _midnightTimer;
  late String _visibleCivilDay;

  @override
  void initState() {
    super.initState();
    _visibleCivilDay = LocalCivilDay.key(DateTime.now());
    WidgetsBinding.instance.addObserver(this);
    _scheduleNextMidnight();
    widget.controller.addListener(_onControllerChanged);
    _onControllerChanged();
  }

  @override
  void didUpdateWidget(covariant _AppShell oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.controller != widget.controller) {
      oldWidget.controller.removeListener(_onControllerChanged);
      widget.controller.addListener(_onControllerChanged);
      _onControllerChanged();
    }
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed) {
      _refreshCivilDay(checkTimezone: true);
    }
  }

  @override
  void didChangeAccessibilityFeatures() {
    // iOS reduceMotion is not represented by MediaQuery.disableAnimations.
    if (mounted) setState(() {});
  }

  void _scheduleNextMidnight() {
    _midnightTimer?.cancel();
    final now = DateTime.now();
    final next = LocalCivilDay.nextMidnight(now);
    _midnightTimer = Timer(
      next.difference(now) + const Duration(milliseconds: 250),
      _refreshCivilDay,
    );
  }

  void _refreshCivilDay({bool checkTimezone = false}) {
    if (!mounted) return;
    final today = LocalCivilDay.key(DateTime.now());
    final dayChanged = today != _visibleCivilDay;
    if (dayChanged) {
      _visibleCivilDay = today;
      setState(() {});
    }
    if (dayChanged || checkTimezone) {
      unawaited(
        widget.controller.refreshForCurrentDay(checkTimezone: checkTimezone),
      );
    }
    _scheduleNextMidnight();
  }

  @override
  void dispose() {
    _midnightTimer?.cancel();
    WidgetsBinding.instance.removeObserver(this);
    widget.controller.removeListener(_onControllerChanged);
    super.dispose();
  }

  void _onControllerChanged() {
    if (!mounted || _navigationScheduled) return;
    _navigationScheduled = true;
    WidgetsBinding.instance.addPostFrameCallback((_) {
      _navigationScheduled = false;
      if (!mounted) return;
      final target = widget.controller.takeRetentionTarget();
      if (target == null) return;

      final targetIndex = switch (target.tab) {
        RetentionTab.today => 0,
        RetentionTab.calendar => 1,
        null => null,
      };
      if (targetIndex != null && index != targetIndex) {
        setState(() => index = targetIndex);
      }

      final observanceId = target.observanceId;
      if (observanceId == null) return;
      final record = widget.controller.catalog?.byId[observanceId];
      if (record == null) return;
      Navigator.of(context).push(
        MaterialPageRoute<void>(
          builder: (_) => ObservanceDetailPage(
            observance: record,
            controller: widget.controller,
          ),
        ),
      );
    });
  }

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    final pages = [
      TodayPage(controller: widget.controller),
      CalendarPage(controller: widget.controller),
      DiscoverPage(controller: widget.controller),
      SavedPage(controller: widget.controller),
      SettingsPage(controller: widget.controller),
    ];

    return LayoutBuilder(
      builder: (context, constraints) {
        final destinations = <NavigationDestination>[
          NavigationDestination(
            icon: const Icon(Icons.today_outlined),
            selectedIcon: const Icon(Icons.today_rounded),
            label: l10n.today,
          ),
          NavigationDestination(
            icon: const Icon(Icons.calendar_month_outlined),
            selectedIcon: const Icon(Icons.calendar_month_rounded),
            label: l10n.calendar,
          ),
          NavigationDestination(
            icon: const Icon(Icons.explore_outlined),
            selectedIcon: const Icon(Icons.explore_rounded),
            label: l10n.discover,
          ),
          NavigationDestination(
            icon: const Icon(Icons.favorite_border_rounded),
            selectedIcon: const Icon(Icons.favorite_rounded),
            label: l10n.saved,
          ),
          NavigationDestination(
            icon: const Icon(Icons.settings_outlined),
            selectedIcon: const Icon(Icons.settings_rounded),
            label: l10n.settings,
          ),
        ];

        if (constraints.maxWidth >= 900) {
          return Scaffold(
            body: SafeArea(
              child: Column(
                children: [
                  AdaptiveBannerSlot(
                    controller: widget.controller.monetization,
                  ),
                  Expanded(
                    child: Row(
                      children: [
                        FocusTraversalGroup(
                          key: const ValueKey<String>(
                            'standard-navigation-focus-group',
                          ),
                          policy: WidgetOrderTraversalPolicy(),
                          child: NavigationRail(
                            selectedIndex: index,
                            onDestinationSelected: (value) =>
                                setState(() => index = value),
                            labelType: NavigationRailLabelType.all,
                            destinations: [
                              for (final destination in destinations)
                                NavigationRailDestination(
                                  icon: destination.icon,
                                  selectedIcon: destination.selectedIcon,
                                  label: Text(destination.label),
                                ),
                            ],
                          ),
                        ),
                        const VerticalDivider(width: 1),
                        Expanded(
                          child: Center(
                            child: ConstrainedBox(
                              constraints: const BoxConstraints(maxWidth: 960),
                              child: IndexedStack(
                                index: index,
                                children: pages,
                              ),
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          );
        }

        return Scaffold(
          body: Column(
            children: [
              AdaptiveBannerSlot(controller: widget.controller.monetization),
              Expanded(
                child: IndexedStack(index: index, children: pages),
              ),
            ],
          ),
          bottomNavigationBar: Builder(
            builder: (context) {
              final textScale = MediaQuery.textScalerOf(context).scale(1);
              final reduceMotion = WidgetsBinding
                  .instance
                  .platformDispatcher
                  .accessibilityFeatures
                  .reduceMotion;
              if (textScale >= 1.5) {
                return _CompactAccessibleNavigationBar(
                  destinations: destinations,
                  selectedIndex: index,
                  reduceMotion: reduceMotion,
                  onDestinationSelected: (value) =>
                      setState(() => index = value),
                );
              }

              return FocusTraversalGroup(
                key: const ValueKey<String>('standard-navigation-focus-group'),
                policy: WidgetOrderTraversalPolicy(),
                child: NavigationBar(
                  height: 80,
                  animationDuration: selectionMotionDuration(
                    disableAnimations: MediaQuery.disableAnimationsOf(context),
                    reduceMotion: reduceMotion,
                  ),
                  labelBehavior: constraints.maxWidth < 430
                      ? NavigationDestinationLabelBehavior.onlyShowSelected
                      : NavigationDestinationLabelBehavior.alwaysShow,
                  selectedIndex: index,
                  onDestinationSelected: (value) =>
                      setState(() => index = value),
                  destinations: destinations,
                ),
              );
            },
          ),
        );
      },
    );
  }
}

class _CompactAccessibleNavigationBar extends StatelessWidget {
  const _CompactAccessibleNavigationBar({
    required this.destinations,
    required this.selectedIndex,
    required this.reduceMotion,
    required this.onDestinationSelected,
  });

  final List<NavigationDestination> destinations;
  final int selectedIndex;
  final bool reduceMotion;
  final ValueChanged<int> onDestinationSelected;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    final selectionDuration = selectionMotionDuration(
      disableAnimations: MediaQuery.disableAnimationsOf(context),
      reduceMotion: reduceMotion,
      normalDuration: WorldDays2027Tokens.subtleFeedback,
    )!;
    return Material(
      color: colors.surfaceContainer,
      child: SafeArea(
        top: false,
        child: SizedBox(
          height: 72,
          child: FocusTraversalGroup(
            policy: OrderedTraversalPolicy(),
            child: Row(
              children: [
                for (var i = 0; i < destinations.length; i++)
                  Expanded(
                    child: FocusTraversalOrder(
                      order: NumericFocusOrder(i.toDouble()),
                      child: Semantics(
                        button: true,
                        selected: i == selectedIndex,
                        label: destinations[i].label,
                        child: Tooltip(
                          message: destinations[i].label,
                          child: InkResponse(
                            onTap: () => onDestinationSelected(i),
                            radius: 28,
                            child: Center(
                              child: AnimatedContainer(
                                // A system preference change during animation
                                // resets this decoration, not the focus target.
                                key: ValueKey(
                                  selectionDuration == Duration.zero,
                                ),
                                duration: selectionDuration,
                                padding: const EdgeInsets.symmetric(
                                  horizontal: 14,
                                  vertical: 8,
                                ),
                                decoration: BoxDecoration(
                                  color: i == selectedIndex
                                      ? colors.secondaryContainer
                                      : Colors.transparent,
                                  borderRadius: BorderRadius.circular(22),
                                ),
                                child: IconTheme(
                                  data: IconThemeData(
                                    color: i == selectedIndex
                                        ? colors.onSecondaryContainer
                                        : colors.onSurfaceVariant,
                                  ),
                                  child: i == selectedIndex
                                      ? (destinations[i].selectedIcon ??
                                            destinations[i].icon)
                                      : destinations[i].icon,
                                ),
                              ),
                            ),
                          ),
                        ),
                      ),
                    ),
                  ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
