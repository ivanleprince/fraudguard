class AppConstants {
  // ── API ──────────────────────────────────────────────────────────────────
  // localhost for Windows/Web dev; use http://10.0.2.2:8000 for Android emulator
  static const String baseUrl = 'http://localhost:8000';

  // ── App ──────────────────────────────────────────────────────────────────
  static const String appName = 'FraudGuard';
  static const String appVersion = '1.0.0';

  // ── Risk thresholds (must mirror backend config) ─────────────────────────
  static const double riskLow  = 0.30;
  static const double riskHigh = 0.65;

  // ── Scam type labels & icons ──────────────────────────────────────────────
  static const Map<String, String> scamTypeLabels = {
    'fake_momo_credit': 'Fake MoMo Credit',
    'refund_scam':      'Refund Scam',
    'fake_agent':       'Fake Agent',
    'fake_prize':       'Fake Prize',
    'pin_request':      'PIN / OTP Request',
    'fake_error':       'Fake Error',
    'other':            'Other',
  };

  static String scamLabel(String? type) =>
      scamTypeLabels[type] ?? (type ?? 'Unknown');
}
