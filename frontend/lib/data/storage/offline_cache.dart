import 'package:hive_flutter/hive_flutter.dart';

/// Hive-backed offline cache of verified scammer phone numbers.
///
/// Synced from GET /api/v1/numbers/verified-scammers on app launch.
/// Provides instant local lookups when the device is offline or the API is slow.
class OfflineCache {
  static const _boxName = 'verified_scammers';
  static const _metaBox = 'cache_meta';
  static const _syncKey = 'last_synced';

  static Box<String>? _box;
  static Box<dynamic>? _meta;

  static Future<void> init() async {
    await Hive.initFlutter();
    _box  = await Hive.openBox<String>(_boxName);
    _meta = await Hive.openBox(_metaBox);
  }

  /// Returns true if a number is in the local verified-scammer cache.
  static bool isVerifiedScammer(String phoneNumber) {
    return _box?.containsKey(phoneNumber) ?? false;
  }

  /// Returns the most common scam type stored for this number, or null.
  static String? mostCommonScam(String phoneNumber) {
    return _box?.get(phoneNumber);
  }

  /// How many numbers are cached locally.
  static int get count => _box?.length ?? 0;

  /// When was the cache last synced with the server?
  static DateTime? get lastSynced {
    final ts = _meta?.get(_syncKey) as int?;
    return ts != null ? DateTime.fromMillisecondsSinceEpoch(ts) : null;
  }

  /// Whether the cache is stale (older than 24 h) and should be re-synced.
  static bool get isStale {
    final ls = lastSynced;
    if (ls == null) return true;
    return DateTime.now().difference(ls).inHours >= 24;
  }

  /// Replace the entire cache with a fresh list from the server.
  static Future<void> populate(List<Map<String, dynamic>> numbers) async {
    final box = _box;
    if (box == null) return;
    await box.clear();
    for (final n in numbers) {
      final phone = n['phone_number'] as String?;
      final scam  = n['most_common_scam'] as String? ?? '';
      if (phone != null) {
        await box.put(phone, scam);
      }
    }
    await _meta?.put(_syncKey, DateTime.now().millisecondsSinceEpoch);
  }

  static Future<void> clear() async {
    await _box?.clear();
    await _meta?.clear();
  }
}
