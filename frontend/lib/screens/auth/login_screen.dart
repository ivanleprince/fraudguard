import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../core/theme.dart';
import '../../providers/auth_provider.dart';
import '../../services/biometric_service.dart';

class LoginScreen extends ConsumerStatefulWidget {
  const LoginScreen({super.key});

  @override
  ConsumerState<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends ConsumerState<LoginScreen> {
  final _formKey    = GlobalKey<FormState>();
  final _phoneCtr   = TextEditingController();
  final _pinCtr     = TextEditingController();
  bool _pinVisible  = false;
  bool _loading     = false;
  bool _biometricAvailable = false;
  bool _biometricEnabled   = false;

  @override
  void initState() {
    super.initState();
    _checkBiometric();
  }

  Future<void> _checkBiometric() async {
    final available = await BiometricService.isAvailable();
    final enabled   = await BiometricService.isEnabled();
    if (mounted) {
      setState(() {
        _biometricAvailable = available;
        _biometricEnabled   = enabled;
      });
      // Auto-trigger biometric if enabled and tokens exist
      if (available && enabled) {
        _loginWithBiometric();
      }
    }
  }

  Future<void> _submit() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() => _loading = true);

    final phone = _phoneCtr.text.trim();
    final pin   = _pinCtr.text.trim();
    final fullPhone = phone.startsWith('+') ? phone : '+250$phone';

    await ref.read(authProvider.notifier).login(phone: fullPhone, pin: pin);
    if (mounted) setState(() => _loading = false);
  }

  Future<void> _loginWithBiometric() async {
    final authenticated = await BiometricService.authenticate();
    if (!authenticated || !mounted) return;

    // Biometric success — use stored tokens to restore session via /me
    await ref.read(authProvider.notifier).restoreSession();
  }

  @override
  void dispose() {
    _phoneCtr.dispose();
    _pinCtr.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final error = ref.watch(authProvider).error;

    return Scaffold(
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 32),
          child: Form(
            key: _formKey,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const SizedBox(height: 24),

                // Logo
                Center(
                  child: Container(
                    width: 72,
                    height: 72,
                    decoration: BoxDecoration(
                      color: AppTheme.primary.withOpacity(0.10),
                      shape: BoxShape.circle,
                    ),
                    child: const Icon(Icons.shield, size: 40, color: AppTheme.primary),
                  ),
                ),
                const SizedBox(height: 24),

                Center(
                  child: Text('Welcome back',
                      style: GoogleFonts.nunito(fontSize: 26, fontWeight: FontWeight.w800)),
                ),
                const SizedBox(height: 6),
                Center(
                  child: Text('Sign in to FraudGuard',
                      style: TextStyle(color: Colors.grey.shade600, fontSize: 14)),
                ),
                const SizedBox(height: 36),

                // Error banner
                if (error != null) ...[
                  Container(
                    width: double.infinity,
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: AppTheme.dangerRed.withOpacity(0.08),
                      borderRadius: BorderRadius.circular(10),
                      border: Border.all(color: AppTheme.dangerRed.withOpacity(0.3)),
                    ),
                    child: Text(error,
                        style: TextStyle(color: AppTheme.dangerRed, fontSize: 13)),
                  ),
                  const SizedBox(height: 16),
                ],

                // Biometric quick-login button
                if (_biometricAvailable && _biometricEnabled) ...[
                  Center(
                    child: OutlinedButton.icon(
                      onPressed: _loginWithBiometric,
                      icon: const Icon(Icons.fingerprint, size: 22),
                      label: const Text('Sign in with biometrics'),
                      style: OutlinedButton.styleFrom(
                        minimumSize: const Size(double.infinity, 52),
                      ),
                    ),
                  ),
                  const SizedBox(height: 16),
                  Row(
                    children: [
                      Expanded(child: Divider(color: Colors.grey.shade300)),
                      Padding(
                        padding: const EdgeInsets.symmetric(horizontal: 12),
                        child: Text('or', style: TextStyle(color: Colors.grey.shade500, fontSize: 13)),
                      ),
                      Expanded(child: Divider(color: Colors.grey.shade300)),
                    ],
                  ),
                  const SizedBox(height: 16),
                ],

                // Phone
                Text('Phone Number',
                    style: GoogleFonts.nunito(fontWeight: FontWeight.w700, fontSize: 14)),
                const SizedBox(height: 6),
                TextFormField(
                  controller: _phoneCtr,
                  keyboardType: TextInputType.phone,
                  decoration: const InputDecoration(
                    hintText: '+250 7XX XXX XXX',
                    prefixIcon: Icon(Icons.phone_outlined),
                  ),
                  validator: (v) {
                    if (v == null || v.trim().isEmpty) return 'Enter your phone number';
                    return null;
                  },
                ),
                const SizedBox(height: 16),

                // PIN
                Text('PIN',
                    style: GoogleFonts.nunito(fontWeight: FontWeight.w700, fontSize: 14)),
                const SizedBox(height: 6),
                TextFormField(
                  controller: _pinCtr,
                  keyboardType: TextInputType.number,
                  obscureText: !_pinVisible,
                  maxLength: 6,
                  decoration: InputDecoration(
                    hintText: 'Enter your PIN',
                    prefixIcon: const Icon(Icons.lock_outline),
                    counterText: '',
                    suffixIcon: IconButton(
                      icon: Icon(_pinVisible
                          ? Icons.visibility_off_outlined
                          : Icons.visibility_outlined),
                      onPressed: () => setState(() => _pinVisible = !_pinVisible),
                    ),
                  ),
                  validator: (v) {
                    if (v == null || v.length < 4) return 'Enter your PIN';
                    return null;
                  },
                ),
                const SizedBox(height: 8),

                // Forgot PIN link
                Align(
                  alignment: Alignment.centerRight,
                  child: TextButton(
                    onPressed: () => context.push('/forgot-pin'),
                    style: TextButton.styleFrom(
                      padding: EdgeInsets.zero,
                      minimumSize: Size.zero,
                      tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                    ),
                    child: Text('Forgot PIN?',
                        style: TextStyle(
                            color: AppTheme.primary,
                            fontSize: 13,
                            fontWeight: FontWeight.w600)),
                  ),
                ),
                const SizedBox(height: 20),

                // Submit
                ElevatedButton(
                  onPressed: _loading ? null : _submit,
                  child: _loading
                      ? const SizedBox(
                          height: 20,
                          width: 20,
                          child: CircularProgressIndicator(
                              strokeWidth: 2, color: Colors.white),
                        )
                      : const Text('Sign In'),
                ),
                const SizedBox(height: 20),

                // Register link
                Center(
                  child: TextButton(
                    onPressed: () => context.go('/register'),
                    child: RichText(
                      text: TextSpan(
                        text: "Don't have an account? ",
                        style: TextStyle(color: Colors.grey.shade600, fontSize: 14),
                        children: [
                          TextSpan(
                            text: 'Create one',
                            style: TextStyle(
                              color: AppTheme.primary,
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
