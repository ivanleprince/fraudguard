import '../models/number_models.dart';
import 'api_client.dart';

class NumbersApi {
  static const _base = '/api/v1/numbers';

  static Future<NumberReputation> check(String phone) async {
    final res = await apiClient.get('$_base/${Uri.encodeComponent(phone)}/check');
    return NumberReputation.fromJson(res.data);
  }

  static Future<void> report({
    required String phone,
    required String scamType,
    String? description,
    String? smsContent,
    double? amountLost,
  }) async {
    await apiClient.post('$_base/report', data: {
      'reported_phone': phone,
      'scam_type': scamType,
      if (description != null && description.isNotEmpty) 'description': description,
      if (smsContent != null && smsContent.isNotEmpty)   'sms_content': smsContent,
      if (amountLost != null)                            'amount_lost': amountLost,
    });
  }

  static Future<List<MyReport>> myReports() async {
    final res = await apiClient.get('$_base/my-reports');
    return (res.data as List).map((e) => MyReport.fromJson(e)).toList();
  }

  static Future<void> upvote(String phone) async {
    await apiClient.post('$_base/${Uri.encodeComponent(phone)}/upvote');
  }

  static Future<void> watch(String phone) async {
    await apiClient.post('$_base/${Uri.encodeComponent(phone)}/watch');
  }

  static Future<void> unwatch(String phone) async {
    await apiClient.delete('$_base/${Uri.encodeComponent(phone)}/watch');
  }

  static Future<List<WatchlistEntry>> watchlist() async {
    final res = await apiClient.get('$_base/watchlist');
    return (res.data as List).map((e) => WatchlistEntry.fromJson(e)).toList();
  }

  /// Fetch all verified scammer numbers for local offline cache.
  static Future<List<Map<String, dynamic>>> syncVerifiedScammers() async {
    final res = await apiClient.get('$_base/verified-scammers');
    final numbers = res.data['numbers'] as List;
    return numbers.cast<Map<String, dynamic>>();
  }

  /// Escalate a scam to RNP, MTN, Airtel or RURA.
  static Future<String> escalate({
    required String phone,
    required String escalatedTo,
    String? description,
    double? amountLost,
    String? scamReportId,
  }) async {
    final res = await apiClient.post('$_base/escalate', data: {
      'phone_number': phone,
      'escalated_to': escalatedTo,
      if (description != null) 'description': description,
      if (amountLost != null)  'amount_lost': amountLost,
      if (scamReportId != null) 'scam_report_id': scamReportId,
    });
    return res.data['escalation_id'] as String;
  }
}
