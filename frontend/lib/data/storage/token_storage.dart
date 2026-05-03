import 'package:flutter_secure_storage/flutter_secure_storage.dart';

class TokenStorage {
  static const _store = FlutterSecureStorage(
    aOptions: AndroidOptions(encryptedSharedPreferences: true),
  );

  static const _kAccess  = 'fg_access_token';
  static const _kRefresh = 'fg_refresh_token';

  static Future<void> save({
    required String accessToken,
    required String refreshToken,
  }) =>
      Future.wait([
        _store.write(key: _kAccess, value: accessToken),
        _store.write(key: _kRefresh, value: refreshToken),
      ]);

  static Future<String?> getAccess()  => _store.read(key: _kAccess);
  static Future<String?> getRefresh() => _store.read(key: _kRefresh);

  static Future<void> clear() => Future.wait([
        _store.delete(key: _kAccess),
        _store.delete(key: _kRefresh),
      ]);

  static Future<bool> hasTokens() async =>
      (await _store.read(key: _kAccess)) != null;
}
