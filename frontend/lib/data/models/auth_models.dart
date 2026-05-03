class AuthResponse {
  final String accessToken;
  final String refreshToken;
  final String userId;
  final String name;
  final String phoneNumber;
  final bool isAdmin;

  const AuthResponse({
    required this.accessToken,
    required this.refreshToken,
    required this.userId,
    required this.name,
    required this.phoneNumber,
    required this.isAdmin,
  });

  factory AuthResponse.fromJson(Map<String, dynamic> j) => AuthResponse(
        accessToken:  j['access_token'],
        refreshToken: j['refresh_token'],
        userId:       j['user_id'],
        name:         j['name'],
        phoneNumber:  j['phone_number'],
        isAdmin:      j['is_admin'] ?? false,
      );
}

class ForgotPinResponse {
  final String message;
  final String? devOtp;         // only set in dev mode (no SMS gateway configured)
  final int? expiresInMinutes;

  const ForgotPinResponse({required this.message, this.devOtp, this.expiresInMinutes});

  factory ForgotPinResponse.fromJson(Map<String, dynamic> j) => ForgotPinResponse(
        message:          j['message'] ?? '',
        devOtp:           j['dev_otp'] as String?,
        expiresInMinutes: j['expires_in_minutes'] as int?,
      );
}

class UserProfile {
  final String userId;
  final String phoneNumber;
  final String name;
  final bool isAdmin;
  final int reportsCount;
  final double trustScore;

  const UserProfile({
    required this.userId,
    required this.phoneNumber,
    required this.name,
    required this.isAdmin,
    required this.reportsCount,
    this.trustScore = 1.0,
  });

  factory UserProfile.fromJson(Map<String, dynamic> j) => UserProfile(
        userId:       j['user_id'],
        phoneNumber:  j['phone_number'],
        name:         j['name'],
        isAdmin:      j['is_admin'] ?? false,
        reportsCount: j['reports_count'] ?? 0,
        trustScore:   (j['trust_score'] as num?)?.toDouble() ?? 1.0,
      );

  UserProfile copyWith({String? name, int? reportsCount, double? trustScore}) => UserProfile(
        userId:       userId,
        phoneNumber:  phoneNumber,
        name:         name ?? this.name,
        isAdmin:      isAdmin,
        reportsCount: reportsCount ?? this.reportsCount,
        trustScore:   trustScore ?? this.trustScore,
      );
}
