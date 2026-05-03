class FeedItem {
  final String id;
  final String reportedPhone;
  final String scamType;
  final String? description;
  final double? amountLost;
  final int upvotes;
  final DateTime createdAt;

  const FeedItem({
    required this.id,
    required this.reportedPhone,
    required this.scamType,
    this.description,
    this.amountLost,
    required this.upvotes,
    required this.createdAt,
  });

  factory FeedItem.fromJson(Map<String, dynamic> j) => FeedItem(
        id:            j['id'],
        reportedPhone: j['reported_phone'],
        scamType:      j['scam_type'],
        description:   j['description'],
        amountLost:    (j['amount_lost'] as num?)?.toDouble(),
        upvotes:       j['upvotes'] ?? 0,
        createdAt:     DateTime.parse(j['created_at']),
      );
}

class FeedStats {
  final int totalReports;
  final int verifiedScammers;
  final double totalAmountStolenRwf;
  final List<ScamTypeCount> topScamTypes;

  const FeedStats({
    required this.totalReports,
    required this.verifiedScammers,
    required this.totalAmountStolenRwf,
    required this.topScamTypes,
  });

  factory FeedStats.fromJson(Map<String, dynamic> j) => FeedStats(
        totalReports:          j['total_reports'] ?? 0,
        verifiedScammers:      j['verified_scammers'] ?? 0,
        totalAmountStolenRwf:  (j['total_amount_stolen_rwf'] as num?)?.toDouble() ?? 0.0,
        topScamTypes:          (j['top_scam_types'] as List? ?? [])
            .map((e) => ScamTypeCount.fromJson(e))
            .toList(),
      );
}

class ScamTypeCount {
  final String type;
  final int count;

  const ScamTypeCount({required this.type, required this.count});

  factory ScamTypeCount.fromJson(Map<String, dynamic> j) =>
      ScamTypeCount(type: j['type'], count: j['count']);
}

class TrendingNumber {
  final String phoneNumber;
  final int recentReports;
  final String? scamType;
  final bool verifiedScammer;
  final int totalReports;

  const TrendingNumber({
    required this.phoneNumber,
    required this.recentReports,
    this.scamType,
    required this.verifiedScammer,
    required this.totalReports,
  });

  factory TrendingNumber.fromJson(Map<String, dynamic> j) => TrendingNumber(
        phoneNumber:     j['phone_number'],
        recentReports:   j['recent_reports'],
        scamType:        j['scam_type'],
        verifiedScammer: j['verified_scammer'] ?? false,
        totalReports:    j['total_reports'] ?? 0,
      );
}
