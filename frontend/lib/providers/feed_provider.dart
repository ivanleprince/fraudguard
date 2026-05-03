import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../data/api/api_client.dart';
import '../data/api/feed_api.dart';
import '../data/models/feed_models.dart';

class FeedState {
  final bool isLoading;
  final List<FeedItem> items;
  final FeedStats? stats;
  final List<TrendingNumber> trending;
  final String? error;
  final String? activeFilter; // scam_type filter

  const FeedState({
    this.isLoading = false,
    this.items = const [],
    this.stats,
    this.trending = const [],
    this.error,
    this.activeFilter,
  });

  FeedState copyWith({
    bool? isLoading,
    List<FeedItem>? items,
    FeedStats? stats,
    List<TrendingNumber>? trending,
    String? error,
    String? activeFilter,
    bool clearFilter = false,
  }) =>
      FeedState(
        isLoading:    isLoading    ?? this.isLoading,
        items:        items        ?? this.items,
        stats:        stats        ?? this.stats,
        trending:     trending     ?? this.trending,
        error:        error,
        activeFilter: clearFilter ? null : (activeFilter ?? this.activeFilter),
      );
}

class FeedNotifier extends StateNotifier<FeedState> {
  FeedNotifier() : super(const FeedState()) {
    loadAll();
  }

  Future<void> loadAll() async {
    state = state.copyWith(isLoading: true);
    try {
      final results = await Future.wait([
        FeedApi.getFeed(scamType: state.activeFilter),
        FeedApi.getStats(),
        FeedApi.getTrending(),
      ]);
      state = state.copyWith(
        isLoading: false,
        items:     results[0] as List<FeedItem>,
        stats:     results[1] as FeedStats,
        trending:  results[2] as List<TrendingNumber>,
      );
    } catch (e) {
      state = state.copyWith(isLoading: false, error: friendlyError(e));
    }
  }

  Future<void> applyFilter(String? scamType) async {
    final filter = scamType == state.activeFilter ? null : scamType;
    state = state.copyWith(
      isLoading:    true,
      activeFilter: filter,
      clearFilter:  filter == null,
    );
    try {
      final items = await FeedApi.getFeed(scamType: filter);
      state = state.copyWith(isLoading: false, items: items);
    } catch (e) {
      state = state.copyWith(isLoading: false, error: friendlyError(e));
    }
  }
}

final feedProvider = StateNotifierProvider<FeedNotifier, FeedState>(
  (ref) => FeedNotifier(),
);
