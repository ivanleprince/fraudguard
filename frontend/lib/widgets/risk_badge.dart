import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import '../core/theme.dart';

class RiskBadge extends StatelessWidget {
  final String verdict;
  final bool large;

  const RiskBadge({super.key, required this.verdict, this.large = false});

  @override
  Widget build(BuildContext context) {
    final color = AppTheme.verdictColor(verdict);
    final icon  = AppTheme.verdictIcon(verdict);
    final label = AppTheme.verdictLabel(verdict);

    return Container(
      padding: EdgeInsets.symmetric(
        horizontal: large ? 16 : 10,
        vertical:   large ? 10 : 5,
      ),
      decoration: BoxDecoration(
        color: color.withOpacity(0.12),
        borderRadius: BorderRadius.circular(large ? 12 : 8),
        border: Border.all(color: color.withOpacity(0.4)),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, color: color, size: large ? 22 : 14),
          const SizedBox(width: 6),
          Text(
            label,
            style: GoogleFonts.nunito(
              color: color,
              fontSize: large ? 16 : 12,
              fontWeight: FontWeight.w800,
              letterSpacing: 0.5,
            ),
          ),
        ],
      ),
    );
  }
}
