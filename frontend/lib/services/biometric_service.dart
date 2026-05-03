import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:local_auth/local_auth.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

/// Wraps local_auth with a simple enable/disable preference stored in
/// secure storage. Used on the login screen to offer fingerprint/face login.
class BiometricService {
  static final _auth  = LocalAuthentication();
  static const _store = FlutterSecureStorage(
    aOptions: AndroidOptions(encryptedSharedPreferences: true),
  );

  static const _kEnabled = 'fg_biometric_enabled';

  // ── Capability checks ─────────────────────────────────────────────────────

  /// True if the device supports and has biometrics enrolled.
  static Future<bool> isAvailable() async {
    if (kIsWeb) return false;
    try {
      final canCheck = await _auth.canCheckBiometrics;
      if (!canCheck) return false;
      final biometrics = await _auth.getAvailableBiometrics();
      return biometrics.isNotEmpty;
    } on Exception {
      return false;
    }
  }

  // ── Preference ────────────────────────────────────────────────────────────

  static Future<bool> isEnabled() async {
    final val = await _store.read(key: _kEnabled);
    return val == 'true';
  }

  static Future<void> setEnabled(bool enabled) async {
    await _store.write(key: _kEnabled, value: enabled.toString());
  }

  // ── Authentication ────────────────────────────────────────────────────────

  /// Prompt the user for biometric authentication.
  /// Returns true if authenticated successfully.
  static Future<bool> authenticate() async {
    if (kIsWeb) return false;
    try {
      return await _auth.authenticate(
        localizedReason: 'Sign in to FraudGuard',
        options: const AuthenticationOptions(
          biometricOnly: false,     // allow device PIN as fallback
          stickyAuth: true,
        ),
      );
    } on Exception {
      return false;
    }
  }
}
