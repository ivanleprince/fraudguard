import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../data/api/api_client.dart';
import '../data/api/sms_api.dart';
import '../data/models/sms_models.dart';

class SmsState {
  final bool isLoading;
  final SmsCheckResult? result;
  final String? error;
  final bool feedbackSubmitted;
  final bool feedbackLoading;

  const SmsState({
    this.isLoading = false,
    this.result,
    this.error,
    this.feedbackSubmitted = false,
    this.feedbackLoading = false,
  });

  SmsState copyWith({
    bool? isLoading,
    SmsCheckResult? result,
    String? error,
    bool? feedbackSubmitted,
    bool? feedbackLoading,
  }) =>
      SmsState(
        isLoading:         isLoading         ?? this.isLoading,
        result:            result            ?? this.result,
        error:             error,
        feedbackSubmitted: feedbackSubmitted ?? this.feedbackSubmitted,
        feedbackLoading:   feedbackLoading   ?? this.feedbackLoading,
      );
}

class SmsNotifier extends StateNotifier<SmsState> {
  // Store last sender/message for feedback submission
  String _lastSender  = '';
  String _lastMessage = '';

  SmsNotifier() : super(const SmsState());

  Future<void> checkSms({
    required String sender,
    required String message,
  }) async {
    _lastSender  = sender;
    _lastMessage = message;
    state = const SmsState(isLoading: true);
    try {
      final result = await SmsApi.checkSms(sender: sender, message: message);
      state = SmsState(result: result);
    } catch (e) {
      state = SmsState(error: friendlyError(e));
    }
  }

  Future<void> submitFeedback({required bool userSaysCorrect}) async {
    final result = state.result;
    if (result == null) return;
    state = state.copyWith(feedbackLoading: true);
    try {
      await SmsApi.submitFeedback(
        sender:           _lastSender,
        message:          _lastMessage,
        verdictGiven:     result.verdict,
        userSaysCorrect:  userSaysCorrect,
        analysisSource:   result.analysisSource,
      );
      state = state.copyWith(feedbackLoading: false, feedbackSubmitted: true);
    } catch (_) {
      state = state.copyWith(feedbackLoading: false, feedbackSubmitted: true);
    }
  }

  void reset() {
    _lastSender  = '';
    _lastMessage = '';
    state = const SmsState();
  }
}

final smsProvider = StateNotifierProvider<SmsNotifier, SmsState>(
  (ref) => SmsNotifier(),
);
