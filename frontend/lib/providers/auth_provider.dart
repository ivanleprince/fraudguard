import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../data/api/auth_api.dart';
import '../data/api/api_client.dart';
import '../data/models/auth_models.dart';
import '../data/storage/token_storage.dart';
import '../services/notification_service.dart';

// ── State ──────────────────────────────────────────────────────────────────

enum AuthStatus { unknown, authenticated, unauthenticated }

class AuthState {
  final AuthStatus status;
  final UserProfile? user;
  final String? error;

  const AuthState({
    this.status = AuthStatus.unknown,
    this.user,
    this.error,
  });

  AuthState copyWith({AuthStatus? status, UserProfile? user, String? error}) =>
      AuthState(
        status: status ?? this.status,
        user:   user   ?? this.user,
        error:  error,
      );
}

// ── Notifier ───────────────────────────────────────────────────────────────

class AuthNotifier extends StateNotifier<AuthState> {
  AuthNotifier() : super(const AuthState()) {
    _init();
  }

  Future<void> _init() async {
    if (!await TokenStorage.hasTokens()) {
      state = state.copyWith(status: AuthStatus.unauthenticated);
      return;
    }
    try {
      final profile = await AuthApi.getMe();
      state = AuthState(status: AuthStatus.authenticated, user: profile);
    } catch (_) {
      await TokenStorage.clear();
      state = state.copyWith(status: AuthStatus.unauthenticated);
    }
  }

  Future<bool> login({required String phone, required String pin}) async {
    state = state.copyWith(error: null);
    try {
      final res = await AuthApi.login(phone: phone, pin: pin);
      await TokenStorage.save(
        accessToken: res.accessToken,
        refreshToken: res.refreshToken,
      );
      state = AuthState(
        status: AuthStatus.authenticated,
        user: UserProfile(
          userId:       res.userId,
          phoneNumber:  res.phoneNumber,
          name:         res.name,
          isAdmin:      res.isAdmin,
          reportsCount: 0,
        ),
      );
      NotificationService.registerToken();
      return true;
    } catch (e) {
      state = state.copyWith(
        status: AuthStatus.unauthenticated,
        error:  friendlyError(e),
      );
      return false;
    }
  }

  Future<bool> register({
    required String phone,
    required String name,
    required String pin,
  }) async {
    state = state.copyWith(error: null);
    try {
      final res = await AuthApi.register(phone: phone, name: name, pin: pin);
      await TokenStorage.save(
        accessToken: res.accessToken,
        refreshToken: res.refreshToken,
      );
      state = AuthState(
        status: AuthStatus.authenticated,
        user: UserProfile(
          userId:       res.userId,
          phoneNumber:  res.phoneNumber,
          name:         res.name,
          isAdmin:      res.isAdmin,
          reportsCount: 0,
        ),
      );
      NotificationService.registerToken();
      return true;
    } catch (e) {
      state = state.copyWith(error: friendlyError(e));
      return false;
    }
  }

  Future<void> logout() async {
    final refresh = await TokenStorage.getRefresh();
    if (refresh != null) {
      try { await AuthApi.logout(refresh); } catch (_) {}
    }
    await TokenStorage.clear();
    state = const AuthState(status: AuthStatus.unauthenticated);
  }

  Future<void> refreshProfile() async {
    try {
      final profile = await AuthApi.getMe();
      state = state.copyWith(user: profile);
    } catch (_) {}
  }

  /// Restore session from stored tokens (used after biometric auth).
  Future<void> restoreSession() async {
    if (!await TokenStorage.hasTokens()) {
      state = state.copyWith(status: AuthStatus.unauthenticated);
      return;
    }
    try {
      final profile = await AuthApi.getMe();
      state = AuthState(status: AuthStatus.authenticated, user: profile);
    } catch (_) {
      await TokenStorage.clear();
      state = state.copyWith(status: AuthStatus.unauthenticated);
    }
  }

  /// Soft-delete the account then clear local session.
  Future<bool> deleteAccount() async {
    try {
      await AuthApi.deleteAccount();
      await TokenStorage.clear();
      state = const AuthState(status: AuthStatus.unauthenticated);
      return true;
    } catch (e) {
      state = state.copyWith(error: friendlyError(e));
      return false;
    }
  }
}

// ── Provider ───────────────────────────────────────────────────────────────

final authProvider = StateNotifierProvider<AuthNotifier, AuthState>(
  (ref) => AuthNotifier(),
);
