import '../models/feed_models.dart';
import 'api_client.dart';

class FeedApi {
  static const _base = '/api/v1/feed';

  static Future<List<FeedItem>> getFeed({
    int skip = 0,
    int limit = 20,
    String? scamType,
  }) async {
    final res = await apiClient.get(
      _base,
      queryParameters: {
        'skip': skip,
        'limit': limit,
        if (scamType != null) 'scam_type': scamType,
      },
    );
    return (res.data as List).map((e) => FeedItem.fromJson(e)).toList();
  }

  static Future<FeedStats> getStats() async {
    final res = await apiClient.get('$_base/stats');
    return FeedStats.fromJson(res.data);
  }

  static Future<List<TrendingNumber>> getTrending({int days = 7}) async {
    final res = await apiClient
        .get('$_base/trending', queryParameters: {'days': days});
    return (res.data as List).map((e) => TrendingNumber.fromJson(e)).toList();
  }
}
