import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:receive_sharing_intent/receive_sharing_intent.dart';

import 'app.dart';
import 'data/api/api_client.dart';
import 'data/storage/offline_cache.dart';
import 'services/notification_service.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();

  SystemChrome.setPreferredOrientations([
    DeviceOrientation.portraitUp,
    DeviceOrientation.portraitDown,
  ]);

  initApiClient();

  // Initialise Hive offline cache
  await OfflineCache.init();

  // Firebase / push notifications — gracefully skipped if not configured
  await NotificationService.init();

  runApp(const ProviderScope(child: FraudGuardApp()));
}
