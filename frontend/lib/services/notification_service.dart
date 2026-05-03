import 'dart:io';

import 'package:flutter/foundation.dart';
import 'package:flutter_local_notifications/flutter_local_notifications.dart';

/// Handles local notification display on Android and iOS.
/// Windows shows no notifications (not supported by flutter_local_notifications v18).
/// FCM push notifications require firebase_core + google-services.json to re-enable.
class NotificationService {
  NotificationService._();

  static final _localNotifications = FlutterLocalNotificationsPlugin();

  static const _channelId   = 'fraudguard_alerts';
  static const _channelName = 'FraudGuard Alerts';
  static const _channelDesc = 'Alerts about scam reports on your watchlist';

  static bool get _supported =>
      !kIsWeb && (Platform.isAndroid || Platform.isIOS);

  // ── Initialization ─────────────────────────────────────────────────────────

  static Future<void> init() async {
    if (!_supported) return;

    try {
      const androidSettings = AndroidInitializationSettings('@mipmap/ic_launcher');
      const iosSettings = DarwinInitializationSettings(
        requestAlertPermission: true,
        requestBadgePermission: true,
        requestSoundPermission: true,
      );

      await _localNotifications.initialize(
        const InitializationSettings(
          android: androidSettings,
          iOS: iosSettings,
        ),
      );

      if (Platform.isAndroid) {
        const channel = AndroidNotificationChannel(
          _channelId,
          _channelName,
          description: _channelDesc,
          importance: Importance.high,
        );
        await _localNotifications
            .resolvePlatformSpecificImplementation<
                AndroidFlutterLocalNotificationsPlugin>()
            ?.createNotificationChannel(channel);
      }
    } catch (e) {
      debugPrint('[Notifications] Init failed: $e');
    }
  }

  // ── Public API ─────────────────────────────────────────────────────────────

  static Future<void> show({
    required String title,
    required String body,
    int id = 0,
  }) async {
    if (!_supported) return;
    try {
      await _localNotifications.show(
        id,
        title,
        body,
        const NotificationDetails(
          android: AndroidNotificationDetails(
            _channelId,
            _channelName,
            channelDescription: _channelDesc,
            importance: Importance.high,
            priority: Priority.high,
            icon: '@mipmap/ic_launcher',
          ),
          iOS: DarwinNotificationDetails(),
        ),
      );
    } catch (e) {
      debugPrint('[Notifications] show failed: $e');
    }
  }

  /// No-op — FCM requires Firebase setup (google-services.json).
  static Future<void> registerToken() async {}
}
