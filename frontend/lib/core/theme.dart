import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

class AppTheme {
  // ── Brand colours ─────────────────────────────────────────────────────────
  static const Color primary       = Color(0xFF00695C); // deep teal
  static const Color safeGreen     = Color(0xFF2E7D32);
  static const Color suspiciousAmber= Color(0xFFE65100);
  static const Color dangerRed     = Color(0xFFC62828);
  static const Color cardBg        = Color(0xFFF5F5F5);

  // ── Verdict helpers ───────────────────────────────────────────────────────
  static Color verdictColor(String verdict) {
    switch (verdict.toLowerCase()) {
      case 'fake':       return dangerRed;
      case 'suspicious': return suspiciousAmber;
      default:           return safeGreen;
    }
  }

  static Color statusColor(String status) {
    switch (status.toLowerCase()) {
      case 'dangerous':  return dangerRed;
      case 'suspicious': return suspiciousAmber;
      default:           return Colors.grey.shade600;
    }
  }

  static IconData verdictIcon(String verdict) {
    switch (verdict.toLowerCase()) {
      case 'fake':       return Icons.dangerous;
      case 'suspicious': return Icons.warning_amber_rounded;
      default:           return Icons.check_circle;
    }
  }

  static String verdictLabel(String verdict) {
    switch (verdict.toLowerCase()) {
      case 'fake':       return 'FAKE';
      case 'suspicious': return 'SUSPICIOUS';
      default:           return 'SAFE';
    }
  }

  // ── Material 3 theme ──────────────────────────────────────────────────────
  static final ThemeData light = ThemeData(
    useMaterial3: true,
    colorScheme: ColorScheme.fromSeed(
      seedColor: primary,
      brightness: Brightness.light,
    ),
    textTheme: GoogleFonts.nunitoTextTheme(ThemeData.light().textTheme),
    appBarTheme: AppBarTheme(
      centerTitle: true,
      elevation: 0,
      scrolledUnderElevation: 1,
      titleTextStyle: GoogleFonts.nunito(
        fontSize: 20,
        fontWeight: FontWeight.w700,
        color: Colors.black87,
      ),
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: cardBg,
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: BorderSide.none,
      ),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: BorderSide.none,
      ),
      focusedBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: const BorderSide(color: primary, width: 2),
      ),
      errorBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: const BorderSide(color: dangerRed, width: 1),
      ),
      focusedErrorBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(12),
        borderSide: const BorderSide(color: dangerRed, width: 2),
      ),
      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 16),
    ),
    elevatedButtonTheme: ElevatedButtonThemeData(
      style: ElevatedButton.styleFrom(
        backgroundColor: primary,
        foregroundColor: Colors.white,
        minimumSize: const Size(double.infinity, 52),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
        textStyle: GoogleFonts.nunito(
          fontSize: 16,
          fontWeight: FontWeight.w700,
        ),
        elevation: 0,
      ),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(
        minimumSize: const Size(double.infinity, 52),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
        side: const BorderSide(color: primary),
        textStyle: GoogleFonts.nunito(
          fontSize: 16,
          fontWeight: FontWeight.w700,
        ),
      ),
    ),
    cardTheme: CardThemeData(
      elevation: 0,
      color: Colors.white,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
        side: BorderSide(color: Colors.grey.shade200),
      ),
      margin: EdgeInsets.zero,
    ),
    chipTheme: ChipThemeData(
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
    ),
    navigationBarTheme: NavigationBarThemeData(
      labelTextStyle: WidgetStateProperty.all(
        GoogleFonts.nunito(fontSize: 12, fontWeight: FontWeight.w600),
      ),
    ),
  );
}
