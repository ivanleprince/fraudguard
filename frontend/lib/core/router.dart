import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../providers/auth_provider.dart';
import '../screens/splash_screen.dart';
import '../screens/auth/login_screen.dart';
import '../screens/auth/register_screen.dart';
import '../screens/main_shell.dart';
import '../screens/home/home_screen.dart';
import '../screens/check/check_screen.dart';
import '../screens/report/report_screen.dart';
import '../screens/report/my_reports_screen.dart';
import '../screens/watchlist/watchlist_screen.dart';
import '../screens/profile/profile_screen.dart';
import '../screens/auth/forgot_pin_screen.dart';
import '../screens/escalation/escalation_screen.dart';

// ── Router notifier bridges Riverpod → GoRouter refreshListenable ──────────

class _RouterNotifier extends ChangeNotifier {
  late AuthState _authState;

  void update(AuthState state) {
    _authState = state;
    notifyListeners();
  }

  String? redirect(BuildContext context, GoRouterState state) {
    final status = _authState.status;
    final loc    = state.matchedLocation;

    if (status == AuthStatus.unknown) {
      return loc == '/splash' ? null : '/splash';
    }
    if (status == AuthStatus.unauthenticated) {
      const allowedUnauth = ['/login', '/register', '/forgot-pin'];
      return allowedUnauth.contains(loc) ? null : '/login';
    }
    // Authenticated — bounce away from auth screens
    if (loc == '/splash' || loc == '/login' || loc == '/register') {
      return '/home';
    }
    return null;
  }
}

// ── Provider ───────────────────────────────────────────────────────────────

final routerProvider = Provider<GoRouter>((ref) {
  final notifier = _RouterNotifier();

  ref.listen<AuthState>(authProvider, (_, next) => notifier.update(next));
  notifier.update(ref.read(authProvider));

  return GoRouter(
    initialLocation: '/splash',
    refreshListenable: notifier,
    redirect: notifier.redirect,
    routes: [
      GoRoute(path: '/splash',      builder: (_, __) => const SplashScreen()),
      GoRoute(path: '/login',       builder: (_, __) => const LoginScreen()),
      GoRoute(path: '/register',    builder: (_, __) => const RegisterScreen()),
      GoRoute(path: '/forgot-pin',  builder: (_, __) => const ForgotPinScreen()),
      GoRoute(path: '/escalation',  builder: (_, state) {
        final phone = state.uri.queryParameters['phone'];
        return EscalationScreen(initialPhone: phone);
      }),

      StatefulShellRoute.indexedStack(
        builder: (context, state, shell) => MainShell(shell: shell),
        branches: [
          StatefulShellBranch(routes: [
            GoRoute(path: '/home', builder: (_, __) => const HomeScreen()),
          ]),
          StatefulShellBranch(routes: [
            GoRoute(path: '/check', builder: (_, __) => const CheckScreen()),
          ]),
          StatefulShellBranch(routes: [
            GoRoute(
              path: '/report',
              builder: (_, __) => const ReportScreen(),
              routes: [
                GoRoute(
                  path: 'my-reports',
                  builder: (_, __) => const MyReportsScreen(),
                ),
              ],
            ),
          ]),
          StatefulShellBranch(routes: [
            GoRoute(
              path: '/watchlist',
              builder: (_, __) => const WatchlistScreen(),
            ),
          ]),
          StatefulShellBranch(routes: [
            GoRoute(path: '/profile', builder: (_, __) => const ProfileScreen()),
          ]),
        ],
      ),
    ],
  );
});
