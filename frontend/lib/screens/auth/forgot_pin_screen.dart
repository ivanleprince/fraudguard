import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../core/theme.dart';
import '../../data/api/auth_api.dart';
import '../../data/api/api_client.dart';
import '../../data/models/auth_models.dart';

/// Two-step PIN reset:
///   Step 1 — enter phone number → receive OTP
///   Step 2 — enter OTP + new PIN → PIN is reset
class ForgotPinScreen extends StatefulWidget {
  const ForgotPinScreen({super.key});

  @override
  State<ForgotPinScreen> createState() => _ForgotPinScreenState();
}

class _ForgotPinScreenState extends State<ForgotPinScreen> {
  // Step 1
  final _phoneKey = GlobalKey<FormState>();
  final _phoneCtr = TextEditingController();

  // Step 2
  final _resetKey  = GlobalKey<FormState>();
  final _otpCtr    = TextEditingController();
  final _newPinCtr = TextEditingController();
  final _pin2Ctr   = TextEditingController();

  int    _step       = 1;
  bool   _loading    = false;
  String? _error;
  String? _devOtp;   // shown in dev mode when no SMS gateway is configured

  @override
  void dispose() {
    _phoneCtr.dispose();
    _otpCtr.dispose();
    _newPinCtr.dispose();
    _pin2Ctr.dispose();
    super.dispose();
  }

  Future<void> _requestOtp() async {
    if (!_phoneKey.currentState!.validate()) return;
    setState(() { _loading = true; _error = null; });
    try {
      final phone = _phoneCtr.text.trim();
      final fullPhone = phone.startsWith('+') ? phone : '+250$phone';
      final res = await AuthApi.forgotPin(fullPhone);
      setState(() {
        _loading = false;
        _step    = 2;
        _devOtp  = res.devOtp;
      });
    } catch (e) {
      setState(() { _loading = false; _error = friendlyError(e); });
    }
  }

  Future<void> _resetPin() async {
    if (!_resetKey.currentState!.validate()) return;
    setState(() { _loading = true; _error = null; });
    try {
      final phone = _phoneCtr.text.trim();
      final fullPhone = phone.startsWith('+') ? phone : '+250$phone';
      await AuthApi.resetPin(
        phone:   fullPhone,
        otpCode: _otpCtr.text.trim(),
        newPin:  _newPinCtr.text.trim(),
      );
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('PIN reset successfully. Please sign in.')),
        );
        context.go('/login');
      }
    } catch (e) {
      setState(() { _loading = false; _error = friendlyError(e); });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        leading: BackButton(onPressed: () {
          if (_step == 2) {
            setState(() { _step = 1; _error = null; _devOtp = null; });
          } else {
            context.go('/login');
          }
        }),
        title: const Text('Reset PIN'),
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 24),
          child: _step == 1 ? _buildStep1() : _buildStep2(),
        ),
      ),
    );
  }

  Widget _buildStep1() {
    return Form(
      key: _phoneKey,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Forgot your PIN?',
            style: GoogleFonts.nunito(fontSize: 22, fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 8),
          Text(
            "Enter your registered phone number. We'll send a 6-digit code to reset your PIN.",
            style: TextStyle(color: Colors.grey.shade600, fontSize: 14, height: 1.5),
          ),
          const SizedBox(height: 28),

          if (_error != null) ...[
            _ErrorBanner(_error!),
            const SizedBox(height: 16),
          ],

          _Label('Phone Number'),
          const SizedBox(height: 6),
          TextFormField(
            controller: _phoneCtr,
            keyboardType: TextInputType.phone,
            decoration: const InputDecoration(
              hintText: '+250 7XX XXX XXX',
              prefixIcon: Icon(Icons.phone_outlined),
            ),
            validator: (v) => (v == null || v.trim().isEmpty) ? 'Required' : null,
          ),
          const SizedBox(height: 28),

          ElevatedButton(
            onPressed: _loading ? null : _requestOtp,
            child: _loading
                ? const SizedBox(height: 20, width: 20,
                    child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                : const Text('Send Code'),
          ),
        ],
      ),
    );
  }

  Widget _buildStep2() {
    return Form(
      key: _resetKey,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Enter the code',
            style: GoogleFonts.nunito(fontSize: 22, fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 8),
          Text(
            'We sent a 6-digit code to ${_phoneCtr.text.trim()}. Enter it below along with your new PIN.',
            style: TextStyle(color: Colors.grey.shade600, fontSize: 14, height: 1.5),
          ),

          // Dev mode hint
          if (_devOtp != null) ...[
            const SizedBox(height: 12),
            Container(
              padding: const EdgeInsets.all(10),
              decoration: BoxDecoration(
                color: Colors.blue.shade50,
                borderRadius: BorderRadius.circular(8),
                border: Border.all(color: Colors.blue.shade200),
              ),
              child: Row(
                children: [
                  const Icon(Icons.info_outline, size: 16, color: Colors.blue),
                  const SizedBox(width: 8),
                  Text(
                    'Dev mode — OTP: $_devOtp',
                    style: const TextStyle(color: Colors.blue, fontSize: 13),
                  ),
                ],
              ),
            ),
          ],
          const SizedBox(height: 24),

          if (_error != null) ...[
            _ErrorBanner(_error!),
            const SizedBox(height: 16),
          ],

          _Label('6-Digit Code'),
          const SizedBox(height: 6),
          TextFormField(
            controller: _otpCtr,
            keyboardType: TextInputType.number,
            maxLength: 6,
            decoration: const InputDecoration(
              hintText: '123456',
              prefixIcon: Icon(Icons.pin_outlined),
              counterText: '',
            ),
            validator: (v) =>
                (v == null || v.length != 6) ? 'Enter the 6-digit code' : null,
          ),
          const SizedBox(height: 16),

          _Label('New PIN'),
          const SizedBox(height: 6),
          TextFormField(
            controller: _newPinCtr,
            keyboardType: TextInputType.number,
            obscureText: true,
            maxLength: 6,
            decoration: const InputDecoration(
              hintText: '4–6 digits',
              prefixIcon: Icon(Icons.lock_outline),
              counterText: '',
            ),
            validator: (v) {
              if (v == null || v.length < 4) return 'PIN must be 4–6 digits';
              if (!RegExp(r'^\d+$').hasMatch(v)) return 'Digits only';
              return null;
            },
          ),
          const SizedBox(height: 16),

          _Label('Confirm New PIN'),
          const SizedBox(height: 6),
          TextFormField(
            controller: _pin2Ctr,
            keyboardType: TextInputType.number,
            obscureText: true,
            maxLength: 6,
            decoration: const InputDecoration(
              hintText: 'Re-enter new PIN',
              prefixIcon: Icon(Icons.lock_outline),
              counterText: '',
            ),
            validator: (v) => v != _newPinCtr.text ? 'PINs do not match' : null,
          ),
          const SizedBox(height: 28),

          ElevatedButton(
            onPressed: _loading ? null : _resetPin,
            child: _loading
                ? const SizedBox(height: 20, width: 20,
                    child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                : const Text('Reset PIN'),
          ),
          const SizedBox(height: 12),
          Center(
            child: TextButton(
              onPressed: () => setState(() { _step = 1; _error = null; _devOtp = null; }),
              child: Text("Didn't receive the code? Try again",
                  style: TextStyle(color: AppTheme.primary, fontSize: 13)),
            ),
          ),
        ],
      ),
    );
  }
}

class _Label extends StatelessWidget {
  final String text;
  const _Label(this.text);
  @override
  Widget build(BuildContext context) => Text(
        text,
        style: GoogleFonts.nunito(fontWeight: FontWeight.w700, fontSize: 14),
      );
}

class _ErrorBanner extends StatelessWidget {
  final String message;
  const _ErrorBanner(this.message);
  @override
  Widget build(BuildContext context) => Container(
        width: double.infinity,
        padding: const EdgeInsets.all(12),
        decoration: BoxDecoration(
          color: AppTheme.dangerRed.withOpacity(0.08),
          borderRadius: BorderRadius.circular(10),
          border: Border.all(color: AppTheme.dangerRed.withOpacity(0.3)),
        ),
        child: Text(message, style: TextStyle(color: AppTheme.dangerRed, fontSize: 13)),
      );
}
