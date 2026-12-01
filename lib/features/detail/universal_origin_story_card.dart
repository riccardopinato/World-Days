import 'package:flutter/material.dart';

import '../../data/origin_review_repository.dart';
import '../../domain/editorial_entry.dart';
import '../../domain/observance.dart';
import '../../l10n/app_localizations.dart';

/// The common editorial template for EVERY public observance.

/// Canonical metadata is never presented as a researched historical founding.
/// Rich source-specific history is shown only when its research/translation
/// gate was already met. Unsupported fields display an explicit pending state.
class UniversalOriginStoryCard extends StatelessWidget {
  const UniversalOriginStoryCard({
    super.key,
    required this.observance,
    required this.localeCode,
    required this.l10n,
    this.editorial,
  });

  final Observance observance;
  final EditorialEntry? editorial;
  final String localeCode;
  final AppLocalizations l10n;

  @override
  Widget build(BuildContext context) => FutureBuilder<Map<String, Map<String, dynamic>>>(
        future: OriginReviewRepository.load(),
        initialData: OriginReviewRepository.validatedCache,
        builder: (context, snapshot) {
          final row = snapshot.data?[observance.id];
          final allowed = row?['originResearchStatus'] ==
                  'PRIMARY_RESEARCHED_ORIGIN_IT_EN' &&
              row?['runtimeResearchPreviewAllowed'] == true &&
              row?['primaryResearch'] is Map;
          final research = allowed
              ? Map<String, dynamic>.from(row!['primaryResearch'] as Map)
              : null;
          final languages = research?['locale'];
          final locale = localeCode.toLowerCase();
          final localized = languages is Map ? languages[locale] : null;
          // EN/IT source research remains the default. Extra locales are
          // eligible ONLY when their exact source Git blobs and IDs were
          // admitted by the explicit, non-human-certification review ledger.
          // An untranslated or merely generated draft must never leak here.
          final sourceStructuredLocales =
              (row?['sourceStructuredLocaleCodes'] as List? ??
                      const <dynamic>['en', 'it'])
                  .whereType<String>()
                  .toSet();
          final direct = sourceStructuredLocales.contains(locale) &&
                  localized is Map
              ? Map<String, dynamic>.from(localized)
              : null;
          final english = languages is Map && languages['en'] is Map
              ? Map<String, dynamic>.from(languages['en'] as Map)
              : null;
          final reviewedResearch = direct ?? english;
          final isEnglishResearchFallback =
              reviewedResearch != null && direct == null && locale != 'en';
          final hasSpecificOrigin = editorial != null &&
              editorial!.status != 'AI_CONTEXTUAL_SIX_LOCALE' &&
              editorial!.origin.trim().isNotEmpty;
          final origin = direct?['origin']?.toString() ??
              (hasSpecificOrigin ? editorial!.origin : null) ??
              reviewedResearch?['origin']?.toString() ??
              l10n.detailHistoryPending;
          final promoter = reviewedResearch?['promoter']?.toString() ??
              '${l10n.originCardRecordedAuthority} ${observance.authority.name}. '
                  '${l10n.originCardFounderPending}';
          final purpose = direct?['purpose']?.toString() ??
              (editorial?.whyItMatters.trim().isNotEmpty == true
                  ? editorial!.whyItMatters
                  : null) ??
              reviewedResearch?['purpose']?.toString() ??
              l10n.originCardPurposePending;
          final researchFacts = (reviewedResearch?['facts'] as List? ?? const [])
              .map((item) => item.toString().trim())
              .where((item) => item.isNotEmpty)
              .toList(growable: false);
          final authoredFacts = editorial?.quickFacts ?? const <String>[];
          final facts = researchFacts.isNotEmpty
              ? researchFacts
              : authoredFacts.isNotEmpty
                  ? authoredFacts
                  : _canonicalFacts();
          final sourceUrls = (research?['sourceUrls'] as List? ?? const [])
              .map((item) => item.toString())
              .where((url) => Uri.tryParse(url)?.scheme == 'https')
              .toList(growable: false);
          final title = direct?['heading']?.toString() ??
              (hasSpecificOrigin ? l10n.originHistory : null) ??
              reviewedResearch?['heading']?.toString() ??
              l10n.originHistory;
          return Card(
            key: ValueKey<String>(allowed
                ? 'origin-research-preview'
                : 'origin-structured-fallback'),
            child: Padding(
              padding: const EdgeInsets.all(18),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    style: Theme.of(context).textTheme.titleLarge?.copyWith(
                          fontWeight: FontWeight.w800,
                        ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    allowed || hasSpecificOrigin
                        ? l10n.originCardResearchNotice
                        : l10n.originCardResearchPending,
                    style: Theme.of(context).textTheme.bodySmall?.copyWith(
                          color: Theme.of(context).colorScheme.onSurfaceVariant,
                        ),
                  ),
                  if (isEnglishResearchFallback) ...[
                    const SizedBox(height: 6),
                    Text(
                      l10n.originCardEnglishFallback,
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                  ],
                  const SizedBox(height: 16),
                  _StoryParagraph(
                    heading: l10n.originCardHowItBegan,
                    body: origin,
                  ),
                  _StoryParagraph(
                    heading: l10n.originCardWhoEstablished,
                    body: promoter,
                  ),
                  _StoryParagraph(
                    heading: l10n.originCardWhyItExists,
                    body: purpose,
                  ),
                  Text(
                    l10n.originCardWorthKnowing,
                    style: Theme.of(context).textTheme.titleMedium?.copyWith(
                          fontWeight: FontWeight.w700,
                        ),
                  ),
                  const SizedBox(height: 8),
                  for (final fact in facts)
                    Padding(
                      padding: const EdgeInsets.only(bottom: 8),
                      child: Text('• $fact'),
                    ),
                  if (researchFacts.isEmpty && authoredFacts.isEmpty) ...[
                    const SizedBox(height: 4),
                    Text(
                      l10n.originCardFactsPending,
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                  ],
                  if (sourceUrls.isNotEmpty) ...[
                    const SizedBox(height: 12),
                    Text(
                      l10n.originCardResearchSources,
                      style: Theme.of(context).textTheme.titleSmall?.copyWith(
                            fontWeight: FontWeight.w700,
                          ),
                    ),
                    for (final url in sourceUrls)
                      Padding(
                        padding: const EdgeInsets.only(top: 6),
                        child: SelectableText(
                          url,
                          style: TextStyle(
                            color: Theme.of(context).colorScheme.primary,
                          ),
                        ),
                      ),
                  ],
                ],
              ),
            ),
          );
        },
      );

  List<String> _canonicalFacts() {
    final facts = <String>[];
    if (observance.introducedYear != null &&
        observance.introducedYearSource?.trim().isNotEmpty == true) {
      facts.add('${l10n.introducedIn}: ${observance.introducedYear}');
    }
    if (observance.authority.resolution?.trim().isNotEmpty == true) {
      facts.add('${l10n.resolution}: ${observance.authority.resolution}');
    }
    facts.add(
      '${l10n.scope}: ${observance.scope == 'GLOBAL' ? l10n.verifiedScopeGlobal : observance.scope == 'NATIONAL' ? l10n.verifiedScopeNational : l10n.verifiedScopeRegional}',
    );
    return facts;
  }
}

class _StoryParagraph extends StatelessWidget {
  const _StoryParagraph({required this.heading, required this.body});
  final String heading;
  final String body;

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.only(bottom: 14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              heading,
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.w700,
                  ),
            ),
            const SizedBox(height: 6),
            Text(
              body,
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    height: 1.45,
                  ),
            ),
          ],
        ),
      );
}
