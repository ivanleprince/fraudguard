import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:intl/intl.dart';

import '../../core/constants.dart';
import '../../core/theme.dart';
import '../../data/models/number_models.dart';
import '../../providers/numbers_provider.dart';
import '../../widgets/scam_type_chip.dart';

class WatchlistScreen extends ConsumerWidget {
  const WatchlistScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final state = ref.watch(watchlistProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('My Watchlist'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh_outlined),
            onPressed: () => ref.read(watchlistProvider.notifier).load(),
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
                      ref.read(watchlistProvider.notifier).load(),
                  child: const Text('Retry'),
                ),
              ],
            ),
          ),
        ),
        data: (entries) => entries.isEmpty
            ? _EmptyState()
            : RefreshIndicator(
                onRefresh: () =>
                    ref.read(watchlistProvider.notifier).load(),
                child: ListView.separated(
                  padding: const EdgeInsets.all(16),
                  itemCount: entries.length,
                  separatorBuilder: (_, __) => const SizedBox(height: 8),
                  itemBuilder: (context, i) => _WatchlistTile(
                    entry: entries[i],
                    onUnwatch: () => ref
                        .read(watchlistProvider.notifier)
                        .unwatch(entries[i].phoneNumber),
                  ),
                ),
              ),
      ),
    );
  }
}

class _WatchlistTile extends StatelessWidget {
  final WatchlistEntry entry;
  final VoidCallback onUnwatch;

  const _WatchlistTile({required this.entry, required this.onUnwatch});

  @override
  Widget build(BuildContext context) {
    final rep   = entry.reputation;
    final color = AppTheme.statusColor(rep.status);

    return Dismissible(
      key: Key(entry.phoneNumber),
      direction: DismissDirection.endToStart,
      background: Container(
        alignment: Alignment.centerRight,
        padding: const EdgeInsets.only(right: 20),
        decoration: BoxDecoration(
          color: AppTheme.dangerRed.withOpacity(0.15),
          borderRadius: BorderRadius.circular(16),
        ),
        child: const Icon(Icons.bookmark_remove_outlined,
            color: AppTheme.dangerRed),
      ),
      confirmDismiss: (_) async {
        return await showDialog<bool>(
          context: context,
          builder: (_) => AlertDialog(
            title: const Text('Remove from watchlist?'),
            content:
                Text('Stop watching ${entry.phoneNumber}?'),
            actions: [
              TextButton(
                  onPressed: () => Navigator.pop(context, false),
                  child: const Text('Cancel')),
              TextButton(
                  onPressed: () => Navigator.pop(context, true),
                  child: const Text('Remove',
                      style: TextStyle(color: AppTheme.dangerRed))),
            ],
          ),
        );
      },
      onDismissed: (_) => onUnwatch(),
      child: Card(
        child: Padding(
          padding: const EdgeInsets.all(14),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Icon(
                    rep.status == 'dangerous'
                        ? Icons.dangerous
                        : rep.status == 'suspicious'
                            ? Icons.warning_amber_rounded
                            : Icons.check_circle_outline,
                    size: 18,
                    color: color,
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      entry.phoneNumber,
                      style: GoogleFonts.nunito(
                          fontSize: 15, fontWeight: FontWeight.w700),
                    ),
                  ),
                  _StatusBadge(status: rep.status, color: color),
                ],
              ),
              const SizedBox(height: 8),
              Row(
                children: [
                  if (rep.mostCommonScam != null)
                    ScamTypeChip(scamType: rep.mostCommonScam!, small: true),
                  const Spacer(),
                  Text(
                    '${rep.reportCount} report${rep.reportCount == 1 ? '' : 's'}',
                    style: TextStyle(
                        fontSize: 12, color: Colors.grey.shade500),
                  ),
                ],
              ),
              const SizedBox(height: 6),
              Text(
                'Watching since ${DateFormat('MMM d, yyyy').format(entry.watchedSince)}',
                style:
                    TextStyle(fontSize: 11, color: Colors.grey.shade400),
              ),
              const SizedBox(height: 4),
              Text(
                'Swipe left to remove',
                style:
                    TextStyle(fontSize: 11, color: Colors.grey.shade300),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _StatusBadge extends StatelessWidget {
  final String status;
  final Color color;
  const _StatusBadge({required this.status, required this.color});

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
            Icon(Icons.bookmark_border,
                size: 64,
                color: AppTheme.primary.withOpacity(0.25)),
            const SizedBox(height: 16),
            Text(
              'Your watchlist is empty',
              style: GoogleFonts.nunito(
                  fontSize: 18, fontWeight: FontWeight.w700),
            ),
            const SizedBox(height: 8),
            Text(
              'Search for a number in the Check tab and tap Watch to get notified about new reports.',
              textAlign: TextAlign.center,
              style: TextStyle(
                  color: Colors.grey.shade500, fontSize: 13, height: 1.5),
            ),
          ],
        ),
      ),
    );
  }
}
