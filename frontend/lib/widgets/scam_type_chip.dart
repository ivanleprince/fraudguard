import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import '../core/constants.dart';

const _typeColors = <String, Color>{
  'fake_momo_credit': Color(0xFF6A1B9A),
  'refund_scam':      Color(0xFFE65100),
  'fake_agent':       Color(0xFF0277BD),
  'fake_prize':       Color(0xFFF9A825),
  'pin_request':      Color(0xFFC62828),
  'fake_error':       Color(0xFF37474F),
  'other':            Color(0xFF558B2F),
};

const _typeIcons = <String, IconData>{
  'fake_momo_credit': Icons.money_off,
  'refund_scam':      Icons.swap_horiz,
  'fake_agent':       Icons.badge_outlined,
  'fake_prize':       Icons.emoji_events_outlined,
  'pin_request':      Icons.pin_outlined,
  'fake_error':       Icons.error_outline,
  'other':            Icons.help_outline,
};

class ScamTypeChip extends StatelessWidget {
  final String scamType;
  final bool small;

  const ScamTypeChip({super.key, required this.scamType, this.small = false});

  @override
  Widget build(BuildContext context) {
    final color = _typeColors[scamType] ?? Colors.grey.shade700;
    final icon  = _typeIcons[scamType]  ?? Icons.help_outline;
    final label = AppConstants.scamLabel(scamType);

    return Container(
      padding: EdgeInsets.symmetric(
        horizontal: small ? 8 : 10,
        vertical:   small ? 3 : 5,
      ),
      decoration: BoxDecoration(
        color: color.withOpacity(0.10),
        borderRadius: BorderRadius.circular(8),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: small ? 12 : 14, color: color),
          const SizedBox(width: 4),
          Text(
            label,
            style: GoogleFonts.nunito(
              color: color,
              fontSize: small ? 11 : 12,
              fontWeight: FontWeight.w700,
            ),
          ),
        ],
      ),
    );
  }
}
