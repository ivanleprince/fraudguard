import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:intl/intl.dart';
import 'package:receive_sharing_intent/receive_sharing_intent.dart';

import '../../core/constants.dart';
import '../../core/theme.dart';
import '../../providers/sms_provider.dart';
import '../../providers/numbers_provider.dart';
import '../../data/models/sms_models.dart';
import '../../data/models/number_models.dart';
import '../../widgets/risk_badge.dart';
import '../../widgets/scam_type_chip.dart';

class CheckScreen extends StatelessWidget {
  const CheckScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return DefaultTabController(
      length: 2,
      child: Scaffold(
        appBar: AppBar(
          title: const Text('Check'),
          bottom: TabBar(
            labelStyle: GoogleFonts.nunito(
                fontWeight: FontWeight.w700, fontSize: 14),
            tabs: const [
              Tab(icon: Icon(Icons.sms_outlined),     text: 'Check SMS'),
              Tab(icon: Icon(Icons.phone_outlined),   text: 'Check Number'),
            ],
          ),
        ),
        body: const TabBarView(
          children: [
            _SmsTab(),
            _NumberTab(),
          ],
        ),
      ),
    );
  }
}

// ── SMS tab ────────────────────────────────────────────────────────────────

class _SmsTab extends ConsumerStatefulWidget {
  const _SmsTab();

  @override
  ConsumerState<_SmsTab> createState() => _SmsTabState();
}

class _SmsTabState extends ConsumerState<_SmsTab> {
  final _senderCtr  = TextEditingController();
  final _msgCtr     = TextEditingController();
  final _formKey    = GlobalKey<FormState>();

  StreamSubscription? _sharingSubscription;

  @override
  void initState() {
    super.initState();
    // Handle text shared while app is already open
    _sharingSubscription = ReceiveSharingIntent.instance
        .getMediaStream()
        .listen((List<SharedMediaFile> files) {
      // text/plain shares arrive as a single file with path == the text
      if (files.isNotEmpty) {
        final text = files.first.path;
        if (text.isNotEmpty) {
          setState(() => _msgCtr.text = text);
        }
      }
    });

    // Handle text shared when the app was opened from closed state
    ReceiveSharingIntent.instance.getInitialMedia().then((files) {
      if (files.isNotEmpty) {
        final text = files.first.path;
        if (text.isNotEmpty) {
          setState(() => _msgCtr.text = text);
          ReceiveSharingIntent.instance.reset();
        }
      }
    });
  }

  @override
  void dispose() {
    _sharingSubscription?.cancel();
    _senderCtr.dispose();
    _msgCtr.dispose();
    super.dispose();
  }

  void _submit() {
    if (!_formKey.currentState!.validate()) return;
    ref.read(smsProvider.notifier).checkSms(
          sender:  _senderCtr.text.trim(),
          message: _msgCtr.text.trim(),
        );
  }

  @override
  Widget build(BuildContext context) {
    final state = ref.watch(smsProvider);

    return SingleChildScrollView(
      padding: const EdgeInsets.all(20),
      child: Form(
        key: _formKey,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            _SectionLabel('SMS Sender'),
            const SizedBox(height: 6),
            TextFormField(
              controller: _senderCtr,
              decoration: const InputDecoration(
                hintText: 'e.g. MTN, MTNMOMO, or a phone number',
                prefixIcon: Icon(Icons.person_outline),
              ),
              validator: (v) =>
                  (v == null || v.trim().isEmpty) ? 'Required' : null,
            ),
            const SizedBox(height: 16),
            _SectionLabel('SMS Message'),
            const SizedBox(height: 6),
            TextFormField(
              controller: _msgCtr,
              maxLines: 5,
              maxLength: 2000,
              decoration: const InputDecoration(
                hintText: 'Paste the suspicious SMS here...',
                alignLabelWithHint: true,
              ),
              validator: (v) =>
                  (v == null || v.trim().isEmpty) ? 'Required' : null,
            ),
            const SizedBox(height: 6),
            ElevatedButton.icon(
              onPressed: state.isLoading ? null : _submit,
              icon: state.isLoading
                  ? const SizedBox(
                      width: 18,
                      height: 18,
                      child: CircularProgressIndicator(
                          strokeWidth: 2, color: Colors.white),
                    )
                  : const Icon(Icons.shield_outlined),
              label: Text(state.isLoading ? 'Analyzing...' : 'Analyze SMS'),
            ),

            // ── Result ──────────────────────────────────────────────────
            if (state.error != null) ...[
              const SizedBox(height: 20),
              _ErrorBanner(state.error!),
            ],
            if (state.result != null) ...[
              const SizedBox(height: 24),
              _SmsResultCard(result: state.result!),
              const SizedBox(height: 16),
              _FeedbackRow(),
            ],
          ],
        ),
      ),
    );
  }
}

class _SmsResultCard extends StatelessWidget {
  final SmsCheckResult result;
  const _SmsResultCard({required this.result});

  @override
  Widget build(BuildContext context) {
    final pct = (result.riskScore * 100).round();
    final color = AppTheme.verdictColor(result.verdict);

    return Container(
      decoration: BoxDecoration(
        color: color.withOpacity(0.05),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: color.withOpacity(0.25), width: 1.5),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Header
          Container(
            width: double.infinity,
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: color.withOpacity(0.08),
              borderRadius:
                  const BorderRadius.vertical(top: Radius.circular(15)),
            ),
            child: Row(
              children: [
                RiskBadge(verdict: result.verdict, large: true),
                const Spacer(),
                Column(
                  crossAxisAlignment: CrossAxisAlignment.end,
                  children: [
                    Text('Risk Score',
                        style: TextStyle(
                            fontSize: 11, color: Colors.grey.shade600)),
                    Text('$pct%',
                        style: GoogleFonts.nunito(
                          fontSize: 24,
                          fontWeight: FontWeight.w800,
                          color: color,
                        )),
                  ],
                ),
              ],
            ),
          ),

          Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // Risk bar
                ClipRRect(
                  borderRadius: BorderRadius.circular(4),
                  child: LinearProgressIndicator(
                    value: result.riskScore,
                    minHeight: 8,
                    backgroundColor: Colors.grey.shade200,
                    valueColor: AlwaysStoppedAnimation(color),
                  ),
                ),
                const SizedBox(height: 16),

                // Sender info
                _InfoRow(
                  icon: result.isRealSender
                      ? Icons.verified_outlined
                      : Icons.warning_amber_rounded,
                  color: result.isRealSender
                      ? AppTheme.safeGreen
                      : AppTheme.suspiciousAmber,
                  text: result.isRealSender
                      ? 'Sender is an official MTN/Airtel ID'
                      : result.senderIsPhoneNumber
                          ? 'Sender is a phone number — suspicious'
                          : 'Sender ID is unrecognized',
                ),
                const SizedBox(height: 12),

                // Explanation
                Text(
                  result.explanation,
                  style: TextStyle(
                      fontSize: 14,
                      color: Colors.grey.shade800,
                      height: 1.5),
                ),

                // Indicators
                if (result.indicators.isNotEmpty) ...[
                  const SizedBox(height: 14),
                  Text('Signals Detected',
                      style: GoogleFonts.nunito(
                          fontSize: 13, fontWeight: FontWeight.w700)),
                  const SizedBox(height: 8),
                  ...result.indicators.map((ind) => Padding(
                        padding: const EdgeInsets.only(bottom: 4),
                        child: Row(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Icon(Icons.circle,
                                size: 6,
                                color: color),
                            const SizedBox(width: 8),
                            Expanded(
                              child: Text(
                                ind.replaceAll('_', ' '),
                                style: TextStyle(
                                    fontSize: 13,
                                    color: Colors.grey.shade700),
                              ),
                            ),
                          ],
                        ),
                      )),
                ],

                const SizedBox(height: 12),
                Row(
                  children: [
                    Icon(Icons.analytics_outlined,
                        size: 13, color: Colors.grey.shade400),
                    const SizedBox(width: 4),
                    Text(
                      'Analyzed by ${result.analysisSource}',
                      style: TextStyle(
                          fontSize: 11, color: Colors.grey.shade400),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

// ── Feedback row ───────────────────────────────────────────────────────────

class _FeedbackRow extends ConsumerWidget {
  const _FeedbackRow();

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final state = ref.watch(smsProvider);
    if (state.feedbackSubmitted) {
      return Center(
        child: Text('Thanks for your feedback!',
            style: TextStyle(color: Colors.grey.shade600, fontSize: 13)),
      );
    }
    return Row(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        Text('Was this result correct?',
            style: TextStyle(color: Colors.grey.shade600, fontSize: 13)),
        const SizedBox(width: 12),
        _FeedbackButton(
          icon: Icons.thumb_up_outlined,
          color: AppTheme.safeGreen,
          label: 'Yes',
          loading: state.feedbackLoading,
          onTap: () => ref.read(smsProvider.notifier).submitFeedback(userSaysCorrect: true),
        ),
        const SizedBox(width: 8),
        _FeedbackButton(
          icon: Icons.thumb_down_outlined,
          color: AppTheme.dangerRed,
          label: 'No',
          loading: state.feedbackLoading,
          onTap: () => ref.read(smsProvider.notifier).submitFeedback(userSaysCorrect: false),
        ),
      ],
    );
  }
}

class _FeedbackButton extends StatelessWidget {
  final IconData icon;
  final Color color;
  final String label;
  final bool loading;
  final VoidCallback onTap;

  const _FeedbackButton({
    required this.icon,
    required this.color,
    required this.label,
    required this.loading,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return OutlinedButton.icon(
      onPressed: loading ? null : onTap,
      icon: Icon(icon, size: 16, color: color),
      label: Text(label, style: TextStyle(color: color, fontSize: 13)),
      style: OutlinedButton.styleFrom(
        side: BorderSide(color: color.withOpacity(0.4)),
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
        minimumSize: Size.zero,
        tapTargetSize: MaterialTapTargetSize.shrinkWrap,
      ),
    );
  }
}

// ── Number tab ─────────────────────────────────────────────────────────────

class _NumberTab extends ConsumerStatefulWidget {
  const _NumberTab();

  @override
  ConsumerState<_NumberTab> createState() => _NumberTabState();
}

class _NumberTabState extends ConsumerState<_NumberTab> {
  final _phoneCtr = TextEditingController();
  final _formKey  = GlobalKey<FormState>();

  @override
  void dispose() {
    _phoneCtr.dispose();
    super.dispose();
  }

  void _submit() {
    if (!_formKey.currentState!.validate()) return;
    var phone = _phoneCtr.text.trim();
    if (!phone.startsWith('+')) phone = '+250$phone';
    ref.read(numberCheckProvider.notifier).check(phone);
  }

  @override
  Widget build(BuildContext context) {
    final state = ref.watch(numberCheckProvider);

    return SingleChildScrollView(
      padding: const EdgeInsets.all(20),
      child: Form(
        key: _formKey,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            _SectionLabel('Phone Number'),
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
            ElevatedButton.icon(
              onPressed: state.isLoading ? null : _submit,
              icon: state.isLoading
                  ? const SizedBox(
                      width: 18,
                      height: 18,
                      child: CircularProgressIndicator(
                          strokeWidth: 2, color: Colors.white),
                    )
                  : const Icon(Icons.search),
              label: Text(state.isLoading ? 'Checking...' : 'Check Number'),
            ),

            if (state.error != null) ...[
              const SizedBox(height: 20),
              _ErrorBanner(state.error!),
            ],
            if (state.result != null) ...[
              const SizedBox(height: 24),
              _NumberResultCard(result: state.result!),
            ],
          ],
        ),
      ),
    );
  }
}

class _NumberResultCard extends StatelessWidget {
  final NumberReputation result;
  const _NumberResultCard({required this.result});

  @override
  Widget build(BuildContext context) {
    final color = AppTheme.statusColor(result.status);
    final icon  = result.status == 'dangerous'
        ? Icons.dangerous
        : result.status == 'suspicious'
            ? Icons.warning_amber_rounded
            : Icons.check_circle_outline;

    return Container(
      decoration: BoxDecoration(
        color: color.withOpacity(0.05),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: color.withOpacity(0.25), width: 1.5),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Container(
            width: double.infinity,
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: color.withOpacity(0.08),
              borderRadius:
                  const BorderRadius.vertical(top: Radius.circular(15)),
            ),
            child: Row(
              children: [
                Icon(icon, color: color, size: 28),
                const SizedBox(width: 10),
                Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      result.status.toUpperCase(),
                      style: GoogleFonts.nunito(
                        color: color,
                        fontWeight: FontWeight.w800,
                        fontSize: 16,
                      ),
                    ),
                    Text(result.phoneNumber,
                        style: TextStyle(
                            fontSize: 13, color: Colors.grey.shade700)),
                  ],
                ),
                if (result.verifiedScammer) ...[
                  const Spacer(),
                  Container(
                    padding:
                        const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                    decoration: BoxDecoration(
                      color: AppTheme.dangerRed,
                      borderRadius: BorderRadius.circular(6),
                    ),
                    child: const Text('VERIFIED',
                        style: TextStyle(
                            color: Colors.white,
                            fontSize: 10,
                            fontWeight: FontWeight.w800)),
                  ),
                ],
              ],
            ),
          ),
          Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    _Metric(
                        label: 'Reports',
                        value: result.reportCount.toString(),
                        color: color),
                    const SizedBox(width: 16),
                    if (result.totalAmountStolen > 0)
                      _Metric(
                        label: 'Stolen',
                        value: 'RWF ${NumberFormat('#,###').format(result.totalAmountStolen.toInt())}',
                        color: AppTheme.dangerRed,
                      ),
                  ],
                ),
                if (result.mostCommonScam != null) ...[
                  const SizedBox(height: 12),
                  Row(
                    children: [
                      Text('Most common: ',
                          style: TextStyle(
                              fontSize: 13, color: Colors.grey.shade600)),
                      ScamTypeChip(
                          scamType: result.mostCommonScam!, small: true),
                    ],
                  ),
                ],
                const SizedBox(height: 12),
                Text(
                  result.message,
                  style: TextStyle(
                      fontSize: 13,
                      color: Colors.grey.shade800,
                      height: 1.5),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

// ── Shared helpers ─────────────────────────────────────────────────────────

class _SectionLabel extends StatelessWidget {
  final String text;
  const _SectionLabel(this.text);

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
  Widget build(BuildContext context) {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: AppTheme.dangerRed.withOpacity(0.08),
        borderRadius: BorderRadius.circular(10),
        border:
            Border.all(color: AppTheme.dangerRed.withOpacity(0.3)),
      ),
      child: Text(message,
          style: TextStyle(color: AppTheme.dangerRed, fontSize: 13)),
    );
  }
}

class _InfoRow extends StatelessWidget {
  final IconData icon;
  final Color color;
  final String text;
  const _InfoRow(
      {required this.icon, required this.color, required this.text});

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Icon(icon, size: 16, color: color),
        const SizedBox(width: 6),
        Expanded(
          child: Text(text,
              style: TextStyle(fontSize: 13, color: Colors.grey.shade700)),
        ),
      ],
    );
  }
}

class _Metric extends StatelessWidget {
  final String label;
  final String value;
  final Color color;
  const _Metric(
      {required this.label, required this.value, required this.color});

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(value,
            style: GoogleFonts.nunito(
                fontSize: 18, fontWeight: FontWeight.w800, color: color)),
        Text(label,
            style: TextStyle(fontSize: 11, color: Colors.grey.shade600)),
      ],
    );
  }
}
