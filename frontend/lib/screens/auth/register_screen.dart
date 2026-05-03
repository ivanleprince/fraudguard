import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../core/theme.dart';
import '../../providers/auth_provider.dart';

class RegisterScreen extends ConsumerStatefulWidget {
  const RegisterScreen({super.key});

  @override
  ConsumerState<RegisterScreen> createState() => _RegisterScreenState();
}

class _RegisterScreenState extends ConsumerState<RegisterScreen> {
  final _formKey   = GlobalKey<FormState>();
  final _phoneCtr  = TextEditingController();
  final _nameCtr   = TextEditingController();
  final _pinCtr    = TextEditingController();
  final _pin2Ctr   = TextEditingController();
  bool _pinVisible = false;
  bool _loading    = false;

  @override
  void dispose() {
    _phoneCtr.dispose();
    _nameCtr.dispose();
    _pinCtr.dispose();
    _pin2Ctr.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() => _loading = true);

    final phone = _phoneCtr.text.trim();
    final fullPhone = phone.startsWith('+') ? phone : '+250$phone';

    await ref.read(authProvider.notifier).register(
          phone: fullPhone,
          name:  _nameCtr.text.trim(),
          pin:   _pinCtr.text.trim(),
        );
    if (mounted) setState(() => _loading = false);
  }

  @override
  Widget build(BuildContext context) {
    final error = ref.watch(authProvider).error;

    return Scaffold(
      appBar: AppBar(
        leading: BackButton(onPressed: () => context.go('/login')),
        title: const Text('Create Account'),
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 16),
          child: Form(
            key: _formKey,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                if (error != null) ...[
                  Container(
                    width: double.infinity,
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: AppTheme.dangerRed.withOpacity(0.08),
                      borderRadius: BorderRadius.circular(10),
                      border: Border.all(
                          color: AppTheme.dangerRed.withOpacity(0.3)),
                    ),
                    child: Text(error,
                        style: TextStyle(
                            color: AppTheme.dangerRed, fontSize: 13)),
                  ),
                  const SizedBox(height: 16),
                ],

                _label('Phone Number'),
                const SizedBox(height: 6),
                TextFormField(
                  controller: _phoneCtr,
                  keyboardType: TextInputType.phone,
                  decoration: const InputDecoration(
                    hintText: '+250 7XX XXX XXX',
                    prefixIcon: Icon(Icons.phone_outlined),
                  ),
                  validator: (v) =>
                      (v == null || v.trim().isEmpty) ? 'Required' : null,
                ),
                const SizedBox(height: 16),

                _label('Full Name'),
                const SizedBox(height: 6),
                TextFormField(
                  controller: _nameCtr,
                  textCapitalization: TextCapitalization.words,
                  decoration: const InputDecoration(
                    hintText: 'e.g. Amina Uwase',
                    prefixIcon: Icon(Icons.person_outline),
                  ),
                  validator: (v) =>
                      (v == null || v.trim().isEmpty) ? 'Required' : null,
                ),
                const SizedBox(height: 16),

                _label('PIN (4–6 digits)'),
                const SizedBox(height: 6),
                TextFormField(
                  controller: _pinCtr,
                  keyboardType: TextInputType.number,
                  obscureText: !_pinVisible,
                  maxLength: 6,
                  decoration: InputDecoration(
                    hintText: 'Choose a PIN',
                    prefixIcon: const Icon(Icons.lock_outline),
                    counterText: '',
                    suffixIcon: IconButton(
                      icon: Icon(_pinVisible
                          ? Icons.visibility_off_outlined
                          : Icons.visibility_outlined),
                      onPressed: () =>
                          setState(() => _pinVisible = !_pinVisible),
                    ),
                  ),
                  validator: (v) {
                    if (v == null || v.length < 4) {
                      return 'PIN must be 4–6 digits';
                    }
                    if (!RegExp(r'^\d+$').hasMatch(v)) {
                      return 'PIN must be numbers only';
                    }
                    return null;
                  },
                ),
                const SizedBox(height: 16),

                _label('Confirm PIN'),
                const SizedBox(height: 6),
                TextFormField(
                  controller: _pin2Ctr,
                  keyboardType: TextInputType.number,
                  obscureText: !_pinVisible,
                  maxLength: 6,
                  decoration: const InputDecoration(
                    hintText: 'Re-enter your PIN',
                    prefixIcon: Icon(Icons.lock_outline),
                    counterText: '',
                  ),
                  validator: (v) {
                    if (v != _pinCtr.text) return 'PINs do not match';
                    return null;
                  },
                ),
                const SizedBox(height: 28),

                ElevatedButton(
                  onPressed: _loading ? null : _submit,
                  child: _loading
                      ? const SizedBox(
                          height: 20,
                          width: 20,
                          child: CircularProgressIndicator(
                              strokeWidth: 2, color: Colors.white),
                        )
                      : const Text('Create Account'),
                ),
                const SizedBox(height: 16),
                Center(
                  child: TextButton(
                    onPressed: () => context.go('/login'),
                    child: Text('Already have an account? Sign in',
                        style: TextStyle(color: AppTheme.primary)),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _label(String text) => Text(
        text,
        style: GoogleFonts.nunito(fontWeight: FontWeight.w700, fontSize: 14),
      );
}
