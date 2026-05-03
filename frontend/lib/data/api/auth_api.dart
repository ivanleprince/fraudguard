import '../models/auth_models.dart';
import 'api_client.dart';

class AuthApi {
  static const _base = '/api/v1/auth';

  static Future<AuthResponse> register({
    required String phone,
    required String name,
    required String pin,
  }) async {
    final res = await apiClient.post('$_base/register', data: {
      'phone_number': phone,
      'name': name,
      'pin': pin,
    });
    return AuthResponse.fromJson(res.data);
  }

  static Future<AuthResponse> login({
    required String phone,
    required String pin,
  }) async {
    final res = await apiClient.post('$_base/login', data: {
      'phone_number': phone,
      'pin': pin,
    });
    return AuthResponse.fromJson(res.data);
  }

  static Future<void> logout(String refreshToken) async {
    await apiClient.post('$_base/logout', data: {'refresh_token': refreshToken});
  }

  static Future<UserProfile> getMe() async {
    final res = await apiClient.get('$_base/me');
    return UserProfile.fromJson(res.data);
  }

  static Future<void> updateProfile(String name) async {
    await apiClient.put('$_base/me', data: {'name': name});
  }

  static Future<void> changePin({
    required String oldPin,
    required String newPin,
  }) async {
    await apiClient.post('$_base/change-pin', data: {
      'old_pin': oldPin,
      'new_pin': newPin,
    });
  }

  static Future<void> registerFcmToken(String token) async {
    await apiClient.post('$_base/fcm-token', data: {'fcm_token': token});
  }

  /// Request a PIN reset OTP. Returns the OTP code only in dev mode
  /// (when no SMS gateway is configured on the server).
  static Future<ForgotPinResponse> forgotPin(String phone) async {
    final res = await apiClient.post('$_base/forgot-pin', data: {'phone_number': phone});
    return ForgotPinResponse.fromJson(res.data);
  }

  /// Verify OTP and set a new PIN.
  static Future<void> resetPin({
    required String phone,
    required String otpCode,
    required String newPin,
  }) async {
    await apiClient.post('$_base/reset-pin', data: {
      'phone_number': phone,
      'otp_code': otpCode,
      'new_pin': newPin,
    });
  }

  /// Soft-delete the current user's account.
  static Future<void> deleteAccount() async {
    await apiClient.delete('$_base/me');
  }
}
