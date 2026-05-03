import 'package:dio/dio.dart';

import '../../core/constants.dart';
import '../storage/token_storage.dart';

late final Dio apiClient;

void initApiClient() {
  apiClient = Dio(
    BaseOptions(
      baseUrl: AppConstants.baseUrl,
      connectTimeout: const Duration(seconds: 15),
      receiveTimeout: const Duration(seconds: 20),
      headers: {'Content-Type': 'application/json'},
    ),
  )..interceptors.add(_AuthInterceptor());
}

// ── Auth interceptor: injects token + handles silent refresh ──────────────

class _AuthInterceptor extends Interceptor {
  bool _refreshing = false;

  @override
  Future<void> onRequest(
    RequestOptions options,
    RequestInterceptorHandler handler,
  ) async {
    final token = await TokenStorage.getAccess();
    if (token != null) {
      options.headers['Authorization'] = 'Bearer $token';
    }
    handler.next(options);
  }

  @override
  Future<void> onError(
    DioException err,
    ErrorInterceptorHandler handler,
  ) async {
    if (err.response?.statusCode == 401 && !_refreshing) {
      _refreshing = true;
      try {
        final refresh = await TokenStorage.getRefresh();
        if (refresh == null) throw Exception('no refresh token');

        final res = await Dio().post(
          '${AppConstants.baseUrl}/api/v1/auth/refresh',
          data: {'refresh_token': refresh},
          options: Options(headers: {'Content-Type': 'application/json'}),
        );

        await TokenStorage.save(
          accessToken:  res.data['access_token'],
          refreshToken: res.data['refresh_token'],
        );

        err.requestOptions.headers['Authorization'] =
            'Bearer ${res.data['access_token']}';
        final retried = await apiClient.fetch(err.requestOptions);
        handler.resolve(retried);
        return;
      } catch (_) {
        await TokenStorage.clear();
      } finally {
        _refreshing = false;
      }
    }
    handler.next(err);
  }
}

// ── Error helper ──────────────────────────────────────────────────────────

String friendlyError(Object e) {
  if (e is DioException) {
    final detail = e.response?.data?['detail'];
    if (detail != null) return detail.toString();
    switch (e.type) {
      case DioExceptionType.connectionTimeout:
      case DioExceptionType.receiveTimeout:
        return 'Connection timed out. Check your internet.';
      case DioExceptionType.connectionError:
        return 'Cannot reach the server. Check your network.';
      default:
        break;
    }
    final code = e.response?.statusCode;
    if (code == 409) return 'Phone number already registered.';
    if (code == 401) return 'Incorrect phone number or PIN.';
    if (code == 403) return 'Account is deactivated.';
    if (code == 429) return 'Too many requests. Please wait a moment.';
  }
  return 'Something went wrong. Please try again.';
}
