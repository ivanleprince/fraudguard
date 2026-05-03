class NumberReputation {
  final String phoneNumber;
  final String status;           // unknown | suspicious | dangerous
  final int reportCount;
  final bool verifiedScammer;
  final String? mostCommonScam;
  final double totalAmountStolen;
  final DateTime? lastReportedAt;
  final String message;

  const NumberReputation({
    required this.phoneNumber,
    required this.status,
    required this.reportCount,
    required this.verifiedScammer,
    this.mostCommonScam,
    required this.totalAmountStolen,
    this.lastReportedAt,
    required this.message,
  });

  factory NumberReputation.fromJson(Map<String, dynamic> j) => NumberReputation(
        phoneNumber:       j['phone_number'],
        status:            j['status'],
        reportCount:       j['report_count'] ?? 0,
        verifiedScammer:   j['verified_scammer'] ?? false,
        mostCommonScam:    j['most_common_scam'],
        totalAmountStolen: (j['total_amount_stolen'] as num?)?.toDouble() ?? 0.0,
        lastReportedAt:    j['last_reported_at'] != null
            ? DateTime.tryParse(j['last_reported_at'])
            : null,
        message: j['message'] ?? '',
      );
}

class MyReport {
  final String id;
  final String reportedPhone;
  final String scamType;
  final String? description;
  final double? amountLost;
  final String status;
  final int upvotes;
  final DateTime createdAt;

  const MyReport({
    required this.id,
    required this.reportedPhone,
    required this.scamType,
    this.description,
    this.amountLost,
    required this.status,
    required this.upvotes,
    required this.createdAt,
  });

  factory MyReport.fromJson(Map<String, dynamic> j) => MyReport(
        id:            j['id'],
        reportedPhone: j['reported_phone'],
        scamType:      j['scam_type'],
        description:   j['description'],
        amountLost:    (j['amount_lost'] as num?)?.toDouble(),
        status:        j['status'],
        upvotes:       j['upvotes'] ?? 0,
        createdAt:     DateTime.parse(j['created_at']),
      );
}

class WatchlistEntry {
  final String phoneNumber;
  final DateTime watchedSince;
  final NumberReputation reputation;

  const WatchlistEntry({
    required this.phoneNumber,
    required this.watchedSince,
    required this.reputation,
  });

  factory WatchlistEntry.fromJson(Map<String, dynamic> j) => WatchlistEntry(
        phoneNumber:  j['phone_number'],
        watchedSince: DateTime.parse(j['watched_since']),
        reputation:   NumberReputation.fromJson(j['reputation']),
      );
}
