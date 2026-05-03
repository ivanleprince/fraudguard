import '../models/sms_models.dart';
import 'api_client.dart';

class SmsApi {
  static Future<SmsCheckResult> checkSms({
    required String sender,
    required String message,
  }) async {
    final res = await apiClient.post('/api/v1/sms/check', data: {
      'sender': sender,
      'message': message,
    });
    return SmsCheckResult.fromJson(res.data);
  }

  /// Submit feedback on whether the analysis verdict was correct.
  static Future<void> submitFeedback({
    required String sender,
    required String message,
    required String verdictGiven,
    required bool userSaysCorrect,
    String? analysisSource,
  }) async {
    await apiClient.post('/api/v1/sms/feedback', data: {
      'sender': sender,
      'message': message,
      'verdict_given': verdictGiven,
      'user_says_correct': userSaysCorrect,
      if (analysisSource != null) 'analysis_source': analysisSource,
    });
  }
}
