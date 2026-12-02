import 'package:flutter/material.dart';

import '../../domain/observance.dart';
import '../../l10n/app_localizations.dart';
import '../visual/observance_visuals.dart';
import '../theme/world_days_2027_tokens.dart';

class ObservanceCard extends StatelessWidget {
  const ObservanceCard({
    super.key,
    required this.observance,
    required this.onTap,
    this.favorite = false,
    this.onFavorite,
  });

  final Observance observance;
  final VoidCallback onTap;
  final bool favorite;
  final VoidCallback? onFavorite;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    final l10n = AppLocalizations.of(context);
    final visual = ObservanceVisuals.resolve(observance);
    final title = observance.titleForLocale(
      Localizations.localeOf(context).languageCode,
    );
    final compactArtwork = MediaQuery.textScalerOf(context).scale(1) >= 1.7;

    return Semantics(
      container: true,
      label: '$title. ${observance.authority.name}',
      child: Card(
        child: InkWell(
          borderRadius: BorderRadius.circular(WorldDays2027Tokens.cardRadius),
          onTap: onTap,
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 16),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.center,
              children: [
                ExcludeSemantics(
                  child: Container(
                    width: 4,
                    height: compactArtwork ? 48 : 64,
                    decoration: BoxDecoration(
                      gradient: LinearGradient(
                        begin: Alignment.topCenter,
                        end: Alignment.bottomCenter,
                        colors: visual.colors,
                      ),
                      borderRadius: BorderRadius.circular(4),
                    ),
                  ),
                ),
                const SizedBox(width: WorldDays2027Tokens.spacingS),
                ExcludeSemantics(
                  child: SizedBox.square(
                    dimension: compactArtwork
                        ? WorldDays2027Tokens.compactCardArtwork
                        : WorldDays2027Tokens.cardArtwork,
                    child: ObservanceArtwork(
                      style: visual,
                      borderRadius: BorderRadius.circular(20),
                      foreground: Center(
                        child: Icon(
                          visual.icon,
                          color: Colors.white,
                          size: compactArtwork ? 24 : 28,
                        ),
                      ),
                    ),
                  ),
                ),
                const SizedBox(width: 14),
                Expanded(
                  child: Padding(
                    padding: const EdgeInsets.only(top: 2),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          title,
                          maxLines: 4,
                          overflow: TextOverflow.ellipsis,
                          style: Theme.of(context).textTheme.titleMedium?.copyWith(
                                fontWeight: FontWeight.w800,
                                height: 1.18,
                                letterSpacing: -.2,
                              ),
                        ),
                        const SizedBox(height: 8),
                        Text(
                          observance.authority.name,
                          maxLines: 2,
                          overflow: TextOverflow.ellipsis,
                          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                                color: colors.onSurfaceVariant,
                                height: 1.36,
                              ),
                        ),
                      ],
                    ),
                  ),
                ),
                if (onFavorite != null)
                  IconButton(
                    tooltip: favorite ? l10n.removeFavorite : l10n.addFavorite,
                    onPressed: onFavorite,
                    icon: Icon(
                      favorite
                          ? Icons.favorite_rounded
                          : Icons.favorite_border_rounded,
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
