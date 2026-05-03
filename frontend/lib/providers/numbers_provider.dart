import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../data/api/api_client.dart';
import '../data/api/numbers_api.dart';
import '../data/models/number_models.dart';

// ── Number check ──────────────────────────────────────────────────────────

class NumberCheckState {
  final bool isLoading;
  final NumberReputation? result;
  final String? error;

  const NumberCheckState({this.isLoading = false, this.result, this.error});

  NumberCheckState copyWith({
    bool? isLoading,
    NumberReputation? result,
    String? error,
  }) =>
      NumberCheckState(
        isLoading: isLoading ?? this.isLoading,
        result:    result    ?? this.result,
        error:     error,
      );
}

class NumberCheckNotifier extends StateNotifier<NumberCheckState> {
  NumberCheckNotifier() : super(const NumberCheckState());

  Future<void> check(String phone) async {
    state = const NumberCheckState(isLoading: true);
    try {
      final result = await NumbersApi.check(phone);
      state = NumberCheckState(result: result);
    } catch (e) {
      state = NumberCheckState(error: friendlyError(e));
    }
  }

  void reset() => state = const NumberCheckState();
}

final numberCheckProvider =
    StateNotifierProvider<NumberCheckNotifier, NumberCheckState>(
  (ref) => NumberCheckNotifier(),
);

// ── My reports ────────────────────────────────────────────────────────────

class MyReportsNotifier extends StateNotifier<AsyncValue<List<MyReport>>> {
  MyReportsNotifier() : super(const AsyncValue.loading()) {
    load();
  }

  Future<void> load() async {
    state = const AsyncValue.loading();
    try {
      final reports = await NumbersApi.myReports();
      state = AsyncValue.data(reports);
    } catch (e, st) {
      state = AsyncValue.error(e, st);
    }
  }
}

final myReportsProvider =
    StateNotifierProvider<MyReportsNotifier, AsyncValue<List<MyReport>>>(
  (ref) => MyReportsNotifier(),
);

// ── Watchlist ─────────────────────────────────────────────────────────────

class WatchlistNotifier
    extends StateNotifier<AsyncValue<List<WatchlistEntry>>> {
  WatchlistNotifier() : super(const AsyncValue.loading()) {
    load();
  }

  Future<void> load() async {
    state = const AsyncValue.loading();
    try {
      final list = await NumbersApi.watchlist();
      state = AsyncValue.data(list);
    } catch (e, st) {
      state = AsyncValue.error(e, st);
    }
  }

  Future<void> unwatch(String phone) async {
    try {
      await NumbersApi.unwatch(phone);
      state = AsyncValue.data(
        state.value!.where((e) => e.phoneNumber != phone).toList(),
      );
    } catch (_) {}
  }
}

final watchlistProvider =
    StateNotifierProvider<WatchlistNotifier, AsyncValue<List<WatchlistEntry>>>(
  (ref) => WatchlistNotifier(),
);
