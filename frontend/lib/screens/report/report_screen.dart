import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../core/constants.dart';
import '../../core/theme.dart';
import '../../data/api/api_client.dart';
import '../../data/api/numbers_api.dart';
import '../../providers/numbers_provider.dart';

class ReportScreen extends ConsumerStatefulWidget {
  const ReportScreen({super.key});

  @override
  ConsumerState<ReportScreen> createState() => _ReportScreenState();
}

class _ReportScreenState extends ConsumerState<ReportScreen> {
  final _formKey      = GlobalKey<FormState>();
  final _phoneCtr     = TextEditingController();
  final _descCtr      = TextEditingController();
  final _smsCtr       = TextEditingController();
  final _amountCtr    = TextEditingController();

  String _scamType    = 'refund_scam';
  bool _hasSms        = false;
  bool _loading       = false;
  String? _error;
  bool _success       = false;

  @override
  void dispose() {
    _phoneCtr.dispose();
    _descCtr.dispose();
    _smsCtr.dispose();
    _amountCtr.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() { _loading = true; _error = null; _success = false; });

    var phone = _phoneCtr.text.trim();
    if (!phone.startsWith('+')) phone = '+250$phone';

    final amount = double.tryParse(_amountCtr.text.trim());

    try {
      await NumbersApi.report(
        phone:       phone,
        scamType:    _scamType,
        description: _descCtr.text.trim().isEmpty ? null : _descCtr.text.trim(),
        smsContent:  _hasSms && _smsCtr.text.trim().isNotEmpty
            ? _smsCtr.text.trim()
            : null,
        amountLost:  amount,
      );
      // Refresh my-reports list
      ref.read(myReportsProvider.notifier).load();
      setState(() { _loading = false; _success = true; });
      _formKey.currentState!.reset();
      _phoneCtr.clear();
      _descCtr.clear();
      _smsCtr.clear();
      _amountCtr.clear();
      setState(() { _hasSms = false; _scamType = 'refund_scam'; });
    } catch (e) {
      setState(() { _loading = false; _error = friendlyError(e); });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Report a Scammer'),
        actions: [
          TextButton.icon(
            onPressed: () => context.push('/report/my-reports'),
            icon: const Icon(Icons.list_alt_outlined, size: 18),
            label: const Text('My Reports'),
          ),
        ],
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(20),
        child: Form(
          key: _formKey,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Success banner
              if (_success) ...[
                Container(
                  width: double.infinity,
                  padding: const EdgeInsets.all(14),
                  decoration: BoxDecoration(
                    color: AppTheme.safeGreen.withOpacity(0.08),
                    borderRadius: BorderRadius.circular(12),
                    border: Border.all(
                        color: AppTheme.safeGreen.withOpacity(0.4)),
                  ),
                  child: Row(
                    children: [
                      const Icon(Icons.check_circle_outline,
                          color: AppTheme.safeGreen),
                      const SizedBox(width: 10),
                      const Expanded(
                        child: Text(
                          'Report submitted. Thank you for protecting the community!',
                          style: TextStyle(
                              color: AppTheme.safeGreen, fontSize: 13),
                        ),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 16),
              ],

              // Error banner
              if (_error != null) ...[
                Container(
                  width: double.infinity,
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: AppTheme.dangerRed.withOpacity(0.08),
                    borderRadius: BorderRadius.circular(10),
                    border: Border.all(
                        color: AppTheme.dangerRed.withOpacity(0.3)),
                  ),
                  child: Text(_error!,
                      style: TextStyle(
                          color: AppTheme.dangerRed, fontSize: 13)),
                ),
                const SizedBox(height: 16),
              ],

              _label('Scammer\'s Phone Number'),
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

              _label('Type of Scam'),
              const SizedBox(height: 6),
              DropdownButtonFormField<String>(
                value: _scamType,
                decoration: const InputDecoration(
                  prefixIcon: Icon(Icons.category_outlined),
                ),
                items: AppConstants.scamTypeLabels.entries
                    .map((e) => DropdownMenuItem(
                          value: e.key,
                          child: Text(e.value),
                        ))
                    .toList(),
                onChanged: (v) => setState(() => _scamType = v!),
              ),
              const SizedBox(height: 16),

              _label('Description (optional)'),
              const SizedBox(height: 6),
              TextFormField(
                controller: _descCtr,
                maxLines: 3,
                decoration: const InputDecoration(
                  hintText:
                      'What happened? e.g. "They claimed to send money by mistake and asked me to return it."',
                ),
              ),
              const SizedBox(height: 16),

              // SMS content toggle
              CheckboxListTile(
                value: _hasSms,
                onChanged: (v) => setState(() => _hasSms = v!),
                title: const Text('I have the scam SMS to share'),
                subtitle: const Text(
                    'Helps our AI learn new fraud patterns',
                    style: TextStyle(fontSize: 12)),
                contentPadding: EdgeInsets.zero,
                controlAffinity: ListTileControlAffinity.leading,
              ),
              if (_hasSms) ...[
                const SizedBox(height: 8),
                TextFormField(
                  controller: _smsCtr,
                  maxLines: 4,
                  decoration: const InputDecoration(
                    hintText: 'Paste the scam SMS here...',
                  ),
                ),
                const SizedBox(height: 16),
              ],

              _label('Amount Lost in RWF (optional)'),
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
                    ? const SizedBox(
                        width: 18,
                        height: 18,
                        child: CircularProgressIndicator(
                            strokeWidth: 2, color: Colors.white),
                      )
                    : const Icon(Icons.flag_outlined),
                label:
                    Text(_loading ? 'Submitting...' : 'Submit Report'),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _label(String text) => Text(
        text,
        style:
            GoogleFonts.nunito(fontWeight: FontWeight.w700, fontSize: 14),
      );
}
