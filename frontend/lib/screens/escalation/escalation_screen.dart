import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../core/theme.dart';
import '../../data/api/api_client.dart';
import '../../data/api/numbers_api.dart';

class EscalationScreen extends ConsumerStatefulWidget {
  /// Pre-fill the phone number if coming from a specific report.
  final String? initialPhone;

  const EscalationScreen({super.key, this.initialPhone});

  @override
  ConsumerState<EscalationScreen> createState() => _EscalationScreenState();
}

class _EscalationScreenState extends ConsumerState<EscalationScreen> {
  final _formKey   = GlobalKey<FormState>();
  final _phoneCtr  = TextEditingController();
  final _descCtr   = TextEditingController();
  final _amountCtr = TextEditingController();

  String _authority = 'RNP';
  bool   _loading   = false;
  bool   _success   = false;
  String? _error;

  static const _authorities = ['RNP', 'MTN', 'Airtel', 'RURA'];

  static const _authorityLabels = {
    'RNP':    'Rwanda National Police',
    'MTN':    'MTN Rwanda Fraud Desk',
    'Airtel': 'Airtel Rwanda Security',
    'RURA':   'RURA (Telecoms Regulator)',
  };

  @override
  void initState() {
    super.initState();
    if (widget.initialPhone != null) {
      _phoneCtr.text = widget.initialPhone!;
    }
  }

  @override
  void dispose() {
    _phoneCtr.dispose();
    _descCtr.dispose();
    _amountCtr.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() { _loading = true; _error = null; });

    var phone = _phoneCtr.text.trim();
    if (!phone.startsWith('+')) phone = '+250$phone';
    final amount = double.tryParse(_amountCtr.text.trim());

    try {
      await NumbersApi.escalate(
        phone:       phone,
        escalatedTo: _authority,
        description: _descCtr.text.trim().isEmpty ? null : _descCtr.text.trim(),
        amountLost:  amount,
      );
      setState(() { _loading = false; _success = true; });
    } catch (e) {
      setState(() { _loading = false; _error = friendlyError(e); });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Report to Authorities')),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(20),
        child: _success ? _buildSuccess() : _buildForm(),
      ),
    );
  }

  Widget _buildSuccess() {
    return Center(
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          const SizedBox(height: 40),
          const Icon(Icons.verified_outlined, size: 72, color: AppTheme.safeGreen),
          const SizedBox(height: 16),
          Text('Escalation Submitted',
              style: GoogleFonts.nunito(fontSize: 22, fontWeight: FontWeight.w800)),
          const SizedBox(height: 8),
          Text(
            'Our team will forward this to ${_authorityLabels[_authority] ?? _authority} within 24 hours. Thank you for taking action.',
            textAlign: TextAlign.center,
            style: TextStyle(color: Colors.grey.shade600, fontSize: 14, height: 1.5),
          ),
          const SizedBox(height: 32),
          ElevatedButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Done'),
          ),
        ],
      ),
    );
  }

  Widget _buildForm() {
    return Form(
      key: _formKey,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            padding: const EdgeInsets.all(14),
            decoration: BoxDecoration(
              color: AppTheme.suspiciousAmber.withOpacity(0.08),
              borderRadius: BorderRadius.circular(12),
              border: Border.all(color: AppTheme.suspiciousAmber.withOpacity(0.3)),
            ),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Icon(Icons.info_outline, color: AppTheme.suspiciousAmber, size: 18),
                const SizedBox(width: 10),
                Expanded(
                  child: Text(
                    'This formally escalates the case beyond the FraudGuard community database. Use this when you have suffered financial loss or the scam is ongoing.',
                    style: TextStyle(fontSize: 13, color: Colors.grey.shade700, height: 1.5),
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 24),

          if (_error != null) ...[
            Container(
              width: double.infinity,
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: AppTheme.dangerRed.withOpacity(0.08),
                borderRadius: BorderRadius.circular(10),
                border: Border.all(color: AppTheme.dangerRed.withOpacity(0.3)),
              ),
              child: Text(_error!, style: TextStyle(color: AppTheme.dangerRed, fontSize: 13)),
            ),
            const SizedBox(height: 16),
          ],

          _label("Scammer's Phone Number"),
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
          const SizedBox(height: 16),

          _label('Report to'),
          const SizedBox(height: 6),
          DropdownButtonFormField<String>(
            value: _authority,
            decoration: const InputDecoration(
              prefixIcon: Icon(Icons.account_balance_outlined),
            ),
            items: _authorities.map((a) => DropdownMenuItem(
              value: a,
              child: Text(_authorityLabels[a] ?? a),
            )).toList(),
            onChanged: (v) => setState(() => _authority = v!),
          ),
          const SizedBox(height: 16),

          _label('What happened? (optional but recommended)'),
          const SizedBox(height: 6),
          TextFormField(
            controller: _descCtr,
            maxLines: 4,
            decoration: const InputDecoration(
              hintText: 'Describe the scam, how they contacted you, and what was asked...',
            ),
          ),
          const SizedBox(height: 16),

          _label('Amount Lost in RWF (if any)'),
          const SizedBox(height: 6),
          TextFormField(
            controller: _amountCtr,
            keyboardType: TextInputType.number,
            decoration: const InputDecoration(
              hintText: 'e.g. 50000',
              prefixIcon: Icon(Icons.money_off_outlined),
              prefixText: 'RWF ',
            ),
          ),
          const SizedBox(height: 28),

          ElevatedButton.icon(
            onPressed: _loading ? null : _submit,
            icon: _loading
                ? const SizedBox(width: 18, height: 18,
                    child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                : const Icon(Icons.send_outlined),
            label: Text(_loading ? 'Submitting…' : 'Submit Escalation'),
          ),
        ],
      ),
    );
  }

  Widget _label(String text) => Text(
        text,
        style: GoogleFonts.nunito(fontWeight: FontWeight.w700, fontSize: 14),
      );
}
