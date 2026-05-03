import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:intl/intl.dart';

import '../../core/constants.dart';
import '../../core/theme.dart';
import '../../data/models/number_models.dart';
import '../../providers/numbers_provider.dart';
import '../../widgets/scam_type_chip.dart';

class MyReportsScreen extends ConsumerWidget {
  const MyReportsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final state = ref.watch(myReportsProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('My Reports'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh_outlined),
            onPressed: () => ref.read(myReportsProvider.notifier).load(),
          ),
        ],
      ),
      body: state.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => Center(
          child: Padding(
            padding: const EdgeInsets.all(32),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Icon(Icons.error_outline,
                    size: 48, color: Colors.grey.shade400),
                const SizedBox(height: 12),
                Text(e.toString(),
                    textAlign: TextAlign.center,
                    style: TextStyle(color: Colors.grey.shade600)),
                const SizedBox(height: 16),
                OutlinedButton(
                  onPressed: () =>
                      ref.read(myReportsProvider.notifier).load(),
                  child: const Text('Retry'),
                ),
              ],
            ),
          ),
        ),
        data: (reports) => reports.isEmpty
            ? _EmptyState()
            : RefreshIndicator(
                onRefresh: () => ref.read(myReportsProvider.notifier).load(),
                child: ListView.separated(
                  padding: const EdgeInsets.all(16),
                  itemCount: reports.length,
                  separatorBuilder: (_, __) => const SizedBox(height: 8),
                  itemBuilder: (context, i) =>
                      _ReportTile(report: reports[i]),
                ),
              ),
      ),
    );
  }
}

class _ReportTile extends StatelessWidget {
  final MyReport report;
  const _ReportTile({required this.report});

  @override
  Widget build(BuildContext context) {
    final statusColor = _statusColor(report.status);

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Expanded(
                  child: Text(
                    report.reportedPhone,
                    style: GoogleFonts.nunito(
                        fontSize: 15, fontWeight: FontWeight.w700),
                  ),
                ),
                _StatusChip(
                    status: report.status, color: statusColor),
              ],
            ),
            const SizedBox(height: 8),
            ScamTypeChip(scamType: report.scamType),
            if (report.description != null &&
                report.description!.isNotEmpty) ...[
              const SizedBox(height: 8),
              Text(
                report.description!,
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
                style: TextStyle(
                    fontSize: 13, color: Colors.grey.shade700),
              ),
            ],
            const SizedBox(height: 10),
            Row(
              children: [
                Icon(Icons.schedule_outlined,
                    size: 13, color: Colors.grey.shade400),
                const SizedBox(width: 4),
                Text(
                  DateFormat('MMM d, yyyy').format(report.createdAt),
                  style: TextStyle(
                      fontSize: 12, color: Colors.grey.shade500),
                ),
                if (report.amountLost != null &&
                    report.amountLost! > 0) ...[
                  const SizedBox(width: 12),
                  Icon(Icons.money_off,
                      size: 13, color: AppTheme.dangerRed),
                  const SizedBox(width: 4),
                  Text(
                    'RWF ${NumberFormat('#,###').format(report.amountLost!.toInt())}',
                    style: TextStyle(
                        fontSize: 12, color: AppTheme.dangerRed),
                  ),
                ],
                const Spacer(),
                Icon(Icons.thumb_up_alt_outlined,
                    size: 13, color: Colors.grey.shade400),
                const SizedBox(width: 4),
                Text('${report.upvotes}',
                    style: TextStyle(
                        fontSize: 12, color: Colors.grey.shade500)),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Color _statusColor(String status) {
    switch (status) {
      case 'verified': return AppTheme.safeGreen;
      case 'rejected': return AppTheme.dangerRed;
      default:         return AppTheme.suspiciousAmber;
    }
  }
}

class _StatusChip extends StatelessWidget {
  final String status;
  final Color color;
  const _StatusChip({required this.status, required this.color});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
      decoration: BoxDecoration(
        color: color.withOpacity(0.10),
        borderRadius: BorderRadius.circular(6),
      ),
      child: Text(
        status.toUpperCase(),
        style: TextStyle(
            color: color, fontSize: 10, fontWeight: FontWeight.w800),
      ),
    );
  }
}

class _EmptyState extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(48),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(Icons.flag_outlined,
                size: 56,
                color: AppTheme.primary.withOpacity(0.3)),
            const SizedBox(height: 16),
            Text("You haven't submitted any reports yet",
                textAlign: TextAlign.center,
                style: TextStyle(
                    color: Colors.grey.shade600, fontSize: 15)),
            const SizedBox(height: 8),
            Text(
              'Help protect the community by reporting scammers.',
              textAlign: TextAlign.center,
              style: TextStyle(
                  color: Colors.grey.shade400, fontSize: 13),
            ),
          ],
        ),
      ),
    );
  }
}
