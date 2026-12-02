import 'dart:math';

import 'package:flutter/material.dart';

import '../../app/app_controller.dart';
import '../../core/visual/observance_visuals.dart';
import '../../core/widgets/observance_card.dart';
import '../../core/widgets/editorial_section_heading.dart';
import '../../core/theme/world_days_2027_tokens.dart';
import '../../domain/observance.dart';
import '../../features/detail/observance_detail_page.dart';
import '../../l10n/app_localizations.dart';
import 'around_the_world_page.dart';

class DiscoverPage extends StatefulWidget {
  const DiscoverPage({super.key, required this.controller});
  final AppController controller;

  @override
  State<DiscoverPage> createState() => _DiscoverPageState();
}

class _DiscoverPageState extends State<DiscoverPage> {
  final _search = TextEditingController();
  String? officiality;
  String? visualCollectionKey;
  bool inDepthStoriesOnly = false;

  @override
  void dispose() {
    _search.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    var records = widget.controller.search(_search.text);
    final reviewedIds = widget.controller.catalog?.editorialById.keys.toSet() ??
        const <String>{};
    if (visualCollectionKey != null) {
      records = records.where((item) => ObservanceVisuals.resolve(item).key == visualCollectionKey).toList(growable: false);
    }
    if (officiality != null) {
      records = records
          .where((item) => item.authority.officiality == officiality)
          .toList(growable: false);
    }
    // Only display stories that have actual reviewed in-depth articles.
    // Unreviewed days remain visible via Discover when this is off.
    if (inDepthStoriesOnly) {
      records = records
          .where((item) => reviewedIds.contains(item.id))
          .toList(growable: false);
    }
    // The existing surprise button favours meaningful, substantive
    // reading within the selected filters, without hiding shorter pages.
    final detailed = records
        .where((item) => reviewedIds.contains(item.id))
        .toList(growable: false);
    final surprisePool = detailed.isEmpty ? records : detailed;

    return Scaffold(
      appBar: AppBar(title: Text(l10n.discover)),
      body: CustomScrollView(
        slivers: [
          SliverPadding(
            padding: const EdgeInsets.fromLTRB(16, 0, 16, 18),
            sliver: SliverToBoxAdapter(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Card(
                    clipBehavior: Clip.antiAlias,
                    child: DecoratedBox(
                      decoration: BoxDecoration(
                        gradient: LinearGradient(
                          colors: ObservanceVisuals.forKey('planet').colors,
                          begin: Alignment.topLeft,
                          end: Alignment.bottomRight,
                        ),
                      ),
                      child: ListTile(
                        contentPadding: const EdgeInsets.symmetric(
                          horizontal: 20, vertical: 18,
                        ),
                        leading: Container(
                          padding: const EdgeInsets.all(12),
                          decoration: BoxDecoration(
                            color: Colors.white.withValues(alpha: .16),
                            borderRadius: BorderRadius.circular(18),
                          ),
                          child: const Icon(
                            Icons.public_rounded,
                            color: Colors.white,
                            size: 28,
                          ),
                        ),
                        title: Text(
                          l10n.aroundTheWorld,
                          style: const TextStyle(
                            color: Colors.white, fontWeight: FontWeight.w900,
                          ),
                        ),
                        subtitle: Text(
                          l10n.aroundTheWorldDescription,
                          style: TextStyle(color: Colors.white.withValues(alpha: .88)),
                        ),
                        trailing: const Icon(
                          Icons.arrow_outward_rounded,
                          color: Colors.white,
                          size: 24,
                        ),
                        onTap: () => Navigator.of(context).push(
                          MaterialPageRoute<void>(
                            builder: (_) => AroundTheWorldPage(
                              controller: widget.controller,
                            ),
                          ),
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(height: 18),
                  EditorialSectionHeading(title: l10n.themedCollections),
                  const SizedBox(height: 10),
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      for (final key in ObservanceVisuals.collectionKeys)
                        FilterChip(
                          avatar: Icon(
                            ObservanceVisuals.forKey(key).icon,
                            size: 18,
                            color: ObservanceVisuals.forKey(key).colors.first,
                          ),
                          backgroundColor: ObservanceVisuals.forKey(key)
                              .colors.first.withValues(alpha: .06),
                          selectedColor: ObservanceVisuals.forKey(key)
                              .colors.first.withValues(alpha: .18),
                          side: BorderSide(
                            color: ObservanceVisuals.forKey(key)
                                .colors.first.withValues(alpha: .32),
                          ),
                          label: Text(_collectionLabel(key, l10n)),
                          selected: visualCollectionKey == key,
                          onSelected: (_) => setState(
                            () => visualCollectionKey =
                                visualCollectionKey == key ? null : key,
                          ),
                        ),
                    ],
                  ),
                  const SizedBox(height: WorldDays2027Tokens.spacingL),
                  TextField(
                    controller: _search,
                    onChanged: (_) => setState(() {}),
                    textInputAction: TextInputAction.search,
                    decoration: InputDecoration(
                      hintText: l10n.searchHint,
                      prefixIcon: const Icon(Icons.search_rounded),
                      suffixIcon: _search.text.isEmpty
                          ? null
                          : IconButton(
                              tooltip: l10n.clearSearch,
                              onPressed: () {
                                _search.clear();
                                setState(() {});
                              },
                              icon: const Icon(Icons.close_rounded),
                            ),
                    ),
                  ),
                  const SizedBox(height: 14),
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      FilterChip(
                        key: const ValueKey<String>('discover-in-depth-filter'),
                        avatar: const Icon(Icons.auto_stories_outlined, size: 18),
                        label: Text(l10n.inDepthStories),
                        selected: inDepthStoriesOnly,
                        onSelected: (selected) =>
                            setState(() => inDepthStoriesOnly = selected),
                      ),
                      FilterChip(
                        label: Text(l10n.all),
                        selected: officiality == null,
                        onSelected: (_) => setState(() => officiality = null),
                      ),
                      FilterChip(
                        label: const Text('UN'),
                        selected: officiality == 'OFFICIAL_UN',
                        onSelected: (_) =>
                            setState(() => officiality = 'OFFICIAL_UN'),
                      ),
                      FilterChip(
                        label: const Text('UNESCO'),
                        selected: officiality == 'OFFICIAL_UNESCO',
                        onSelected: (_) =>
                            setState(() => officiality = 'OFFICIAL_UNESCO'),
                      ),
                      FilterChip(
                        label: const Text('WHO'),
                        selected: officiality == 'OFFICIAL_WHO',
                        onSelected: (_) =>
                            setState(() => officiality = 'OFFICIAL_WHO'),
                      ),
                      FilterChip(
                        label: Text(l10n.unAgencies),
                        selected: officiality == 'OFFICIAL_UN_AGENCY',
                        onSelected: (_) => setState(
                          () => officiality = 'OFFICIAL_UN_AGENCY',
                        ),
                      ),
                      FilterChip(
                        label: Text(l10n.institutional),
                        selected: officiality == 'OFFICIAL_INSTITUTIONAL',
                        onSelected: (_) => setState(
                          () => officiality = 'OFFICIAL_INSTITUTIONAL',
                        ),
                      ),
                      FilterChip(
                        label: Text(l10n.recognized),
                        selected: officiality == 'RECOGNIZED_NGO',
                        onSelected: (_) =>
                            setState(() => officiality = 'RECOGNIZED_NGO'),
                      ),
                      FilterChip(
                        label: Text(l10n.popular),
                        selected: officiality == 'POPULAR',
                        onSelected: (_) =>
                            setState(() => officiality = 'POPULAR'),
                      ),
                    ],
                  ),
                  const SizedBox(height: 18),
                  FilledButton.icon(
                    onPressed: surprisePool.isEmpty
                        ? null
                        : () => _open(
                              surprisePool[Random().nextInt(surprisePool.length)],
                            ),
                    icon: const Icon(Icons.casino_rounded),
                    label: Text(l10n.surpriseMe),
                  ),
                  const SizedBox(height: 22),
                  EditorialSectionHeading(
                    title: '${records.length} ${l10n.observances}',
                  ),
                ],
              ),
            ),
          ),
          if (records.isEmpty)
            SliverPadding(
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 32),
              sliver: SliverToBoxAdapter(
                child: Card(
                  child: Padding(
                    padding: const EdgeInsets.all(24),
                    child: Row(
                      children: [
                        const Icon(Icons.search_off_rounded),
                        const SizedBox(width: 12),
                        Expanded(child: Text(l10n.noSearchResults)),
                      ],
                    ),
                  ),
                ),
              ),
            )
          else
            SliverPadding(
              padding: const EdgeInsets.fromLTRB(16, 0, 16, 32),
              sliver: SliverList(
                delegate: SliverChildBuilderDelegate(
                  (context, index) {
                    final record = records[index];
                    return Padding(
                      padding: const EdgeInsets.only(bottom: 10),
                      child: ObservanceCard(
                        observance: record,
                        favorite: widget.controller.isFavorite(record.id),
                        onFavorite: () =>
                            widget.controller.toggleFavorite(record.id),
                        onTap: () => _open(record),
                      ),
                    );
                  },
                  childCount: records.length,
                ),
              ),
            ),
        ],
      ),
    );
  }

  String _collectionLabel(String key, AppLocalizations l10n) {
    return switch (key) {
      'planet' => l10n.collectionPlanet,
      'health' => l10n.collectionHealth,
      'people' => l10n.collectionPeople,
      'learning' => l10n.collectionLearning,
      'culture' => l10n.collectionCulture,
      'food' => l10n.collectionFood,
      'future' => l10n.categoryFuture,
      'community' => l10n.categoryCommunity,
      _ => key,
    };
  }

  void _open(Observance record) {
    Navigator.of(context).push(
      MaterialPageRoute<void>(
        builder: (_) => ObservanceDetailPage(
          observance: record,
          controller: widget.controller,
        ),
      ),
    );
  }
}
