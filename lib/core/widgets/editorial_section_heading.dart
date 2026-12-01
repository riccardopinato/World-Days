import 'package:flutter/material.dart';

import '../theme/world_days_2027_tokens.dart';

/// Reusable, accessible editorial heading without hardcoded display copy.
class EditorialSectionHeading extends StatelessWidget {
  const EditorialSectionHeading({super.key, required this.title, this.trailing});

  final String title;
  final Widget? trailing;

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    return Semantics(
      header: true,
      child: Row(
        children: [
          Container(
            width: 4,
            height: 24,
            decoration: BoxDecoration(
              color: colors.primary,
              borderRadius: BorderRadius.circular(4),
            ),
          ),
          const SizedBox(width: WorldDays2027Tokens.spacingS),
          Expanded(
            child: Text(
              title,
              style: Theme.of(context).textTheme.titleLarge?.copyWith(
                    fontWeight: FontWeight.w800,
                    letterSpacing: -.3,
                  ),
            ),
          ),
          if (trailing != null) ...[
            const SizedBox(width: WorldDays2027Tokens.spacingS),
            trailing!,
          ],
        ],
      ),
    );
  }
}
