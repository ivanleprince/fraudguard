class SmsCheckResult {
  final bool isRealSender;
  final bool senderIsPhoneNumber;
  final double riskScore;
  final String verdict;          // safe | suspicious | fake
  final List<String> indicators;
  final String explanation;
  final String analysisSource;   // regex | claude | regex+claude

  const SmsCheckResult({
    required this.isRealSender,
    required this.senderIsPhoneNumber,
    required this.riskScore,
    required this.verdict,
    required this.indicators,
    required this.explanation,
    required this.analysisSource,
  });

  factory SmsCheckResult.fromJson(Map<String, dynamic> j) => SmsCheckResult(
        isRealSender:        j['is_real_sender'] ?? false,
        senderIsPhoneNumber: j['sender_is_phone_number'] ?? false,
        riskScore:           (j['risk_score'] as num).toDouble(),
        verdict:             j['verdict'],
        indicators:          List<String>.from(j['indicators'] ?? []),
        explanation:         j['explanation'],
        analysisSource:      j['analysis_source'],
      );
}
