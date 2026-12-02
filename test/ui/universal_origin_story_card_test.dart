import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:world_days/data/catalog_repository.dart';
import 'package:world_days/data/origin_review_repository.dart';
import 'package:world_days/features/detail/universal_origin_story_card.dart';
import 'package:world_days/l10n/app_localizations.dart';

import '../support/world_days_test_support.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  late CatalogSnapshot snapshot;
  late Map<String, Map<String, dynamic>> originLedger;
  setUpAll(() async {
    snapshot = await const CatalogRepository().load();
    originLedger = await OriginReviewRepository.load();
  });

  const headings = <String, List<String>>{
    'en': ['How it began', 'Who established it', 'Why it exists', 'Worth knowing'],
    'it': ["Come è nata", "Chi l'ha istituita", 'Perché esiste', 'Da sapere'],
    'es': ['Cómo surgió', 'Quién la estableció', 'Por qué existe', 'Datos de interés'],
    'fr': ['Comment elle est née', "Qui l'a instituée", 'Pourquoi elle existe', 'À savoir'],
    'de': ['Wie sie entstand', 'Wer sie eingeführt hat', 'Warum es sie gibt', 'Wissenswertes'],
    'pt': ['Como surgiu', 'Quem a instituiu', 'Por que existe', 'Vale saber'],
  };

  for (final entry in headings.entries) {
    testWidgets('all four structured headings in ${entry.key}',
        (tester) async {
      final code = entry.key;
      final record = snapshot.byId['world-habitat-day']!;
      await tester.pumpWidget(wrapTestApp(
        Scaffold(
          body: SingleChildScrollView(
            child: Builder(
              builder: (context) => UniversalOriginStoryCard(
                observance: record,
                localeCode: code,
                editorial: snapshot.editorialFor(record.id, code),
                l10n: AppLocalizations.of(context),
              ),
            ),
          ),
        ),
        locale: Locale(code),
      ));
      await tester.pumpAndSettle();
      for (final title in entry.value) {
        expect(find.text(title), findsOneWidget);
      }
      expect(tester.takeException(), isNull);
    });
  }

  testWidgets('gold example retains historical source research, not a generic founder',
      (tester) async {
    const id = 'international-day-of-sport-for-development-and-peace';
    final record = snapshot.byId[id]!;
    expect(originLedger[id]?['originResearchStatus'], 'PRIMARY_RESEARCHED_ORIGIN_IT_EN');
    expect(originLedger[id]?['runtimeResearchPreviewAllowed'], isTrue);
    final research = originLedger[id]!['primaryResearch'] as Map;
    expect((research['sourceUrls'] as List).isNotEmpty, isTrue);
    expect(OriginReviewRepository.validatedCache?[id]?['primaryResearch'],
        isNotNull);
    await tester.pumpWidget(wrapTestApp(
      Scaffold(
        body: SingleChildScrollView(
          child: Builder(
            builder: (context) => UniversalOriginStoryCard(
              observance: record,
              localeCode: 'it',
              editorial: snapshot.editorialFor(record.id, 'it'),
              l10n: AppLocalizations.of(context),
            ),
          ),
        ),
      ),
      locale: const Locale('it'),
    ));
    await tester.pumpAndSettle();
    await tester.pump(const Duration(milliseconds: 200));
    expect(find.text("Chi l'ha istituita"), findsOneWidget);
    expect(find.byKey(const ValueKey<String>('origin-research-preview')),
        findsOneWidget);
    expect(find.text('Fonti della ricostruzione storica'), findsOneWidget);
    expect(find.byKey(const ValueKey<String>('origin-research-preview')),
        findsOneWidget);
    expect(tester.takeException(), isNull);
  });


  testWidgets('pinned researched Spanish founding history is shown without English fallback',
      (tester) async {
    const id = 'world-braille-day';
    final row = originLedger[id]!;
    expect(row['sourceStructuredLocaleCodes'],
        ['en', 'it', 'es', 'fr', 'de', 'pt']);
    final research = row['primaryResearch'] as Map;
    final spanish = research['locale']['es'] as Map;
    final record = snapshot.byId[id]!;
    await tester.pumpWidget(wrapTestApp(
      Scaffold(
        body: SingleChildScrollView(
          child: Builder(
            builder: (context) => UniversalOriginStoryCard(
              observance: record,
              localeCode: 'es',
              editorial: snapshot.editorialFor(id, 'es'),
              l10n: AppLocalizations.of(context),
            ),
          ),
        ),
      ),
      locale: const Locale('es'),
    ));
    await tester.pumpAndSettle();
    expect(find.text(spanish['heading'] as String), findsOneWidget);
    expect(find.text(spanish['promoter'] as String), findsOneWidget);
    expect(find.text('Quién la estableció'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });

  testWidgets('source-only fallback scrolls at 360dp with 200 percent text',
      (tester) async {
    tester.view.physicalSize = const Size(360, 800);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    final record = snapshot.byId['world-habitat-day']!;
    await tester.pumpWidget(wrapTestApp(
      MediaQuery(
        data: const MediaQueryData(textScaler: TextScaler.linear(2)),
        child: Scaffold(
          body: SingleChildScrollView(
            child: Builder(
              builder: (context) => UniversalOriginStoryCard(
                observance: record,
                localeCode: 'it',
                editorial: snapshot.editorialFor(record.id, 'it'),
                l10n: AppLocalizations.of(context),
              ),
            ),
          ),
        ),
      ),
      locale: const Locale('it'),
    ));
    await tester.pumpAndSettle();
    expect(find.text('Da sapere'), findsOneWidget);
    expect(tester.takeException(), isNull);
  });
}
