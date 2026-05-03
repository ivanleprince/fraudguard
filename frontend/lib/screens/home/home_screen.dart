import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:intl/intl.dart';

import '../../core/constants.dart';
import '../../core/theme.dart';
import '../../providers/auth_provider.dart';
import '../../providers/feed_provider.dart';
import '../../widgets/report_card.dart';
import '../../widgets/scam_type_chip.dart';

class HomeScreen extends ConsumerWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final auth  = ref.watch(authProvider);
    final feed  = ref.watch(feedProvider);
    final name  = auth.user?.name.split(' ').first ?? 'there';

    return Scaffold(
      appBar: AppBar(
        title: Row(
          children: [
            const Icon(Icons.shield, color: AppTheme.primary, size: 24),
            const SizedBox(width: 8),
            const Text('FraudGuard'),
          ],
        ),
        centerTitle: false,
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh_outlined),
            onPressed: () => ref.read(feedProvider.notifier).loadAll(),
          ),
        ],
      ),
      body: RefreshIndicator(
        onRefresh: () => ref.read(feedProvider.notifier).loadAll(),
        child: feed.isLoading && feed.items.isEmpty
            ? const Center(child: CircularProgressIndicator())
            : CustomScrollView(
                slivers: [
                  // ── Greeting ──────────────────────────────────────────
                  SliverToBoxAdapter(
                    child: Padding(
                      padding: const EdgeInsets.fromLTRB(20, 20, 20, 4),
                      child: Text(
                        'Hello, $name 👋',
                        style: GoogleFonts.nunito(
                          fontSize: 22,
                          fontWeight: FontWeight.w800,
                        ),
                      ),
                    ),
                  ),
                  SliverToBoxAdapter(
                    child: Padding(
                      padding: const EdgeInsets.fromLTRB(20, 0, 20, 16),
                      child: Text(
                        'Stay safe from MoMo fraud',
                        style: TextStyle(
                            color: Colors.grey.shade600, fontSize: 13),
                      ),
                    ),
                  ),

                  // ── Stats cards ───────────────────────────────────────
                  if (feed.stats != null)
                    SliverToBoxAdapter(
                      child: Padding(
                        padding: const EdgeInsets.symmetric(horizontal: 16),
                        child: Row(
                          children: [
                            _StatCard(
                              icon: Icons.report_outlined,
                              color: AppTheme.suspiciousAmber,
                              label: 'Reports',
                              value: NumberFormat('#,###')
                                  .format(feed.stats!.totalReports),
                            ),
                            const SizedBox(width: 8),
                            _StatCard(
                              icon: Icons.dangerous_outlined,
                              color: AppTheme.dangerRed,
                              label: 'Scammers',
                              value: feed.stats!.verifiedScammers.toString(),
                            ),
                            const SizedBox(width: 8),
                            _StatCard(
                              icon: Icons.money_off,
                              color: Colors.purple.shade700,
                              label: 'RWF Stolen',
                              value: _shortRwf(
                                  feed.stats!.totalAmountStolenRwf),
                            ),
                          ],
                        ),
                      ),
                    ),

                  const SliverToBoxAdapter(child: SizedBox(height: 20)),

                  // ── Trending ──────────────────────────────────────────
                  if (feed.trending.isNotEmpty) ...[
                    SliverToBoxAdapter(
                      child: Padding(
                        padding: const EdgeInsets.fromLTRB(20, 0, 20, 10),
                        child: Text('Trending Scammers',
                            style: GoogleFonts.nunito(
                                fontSize: 16,
                                fontWeight: FontWeight.w800)),
                      ),
                    ),
                    SliverToBoxAdapter(
                      child: SizedBox(
                        height: 88,
                        child: ListView.builder(
                          scrollDirection: Axis.horizontal,
                          padding: const EdgeInsets.symmetric(horizontal: 16),
                          itemCount: feed.trending.length,
                          itemBuilder: (context, i) {
                            final t = feed.trending[i];
                            return _TrendingCard(t: t);
                          },
                        ),
                      ),
                    ),
                    const SliverToBoxAdapter(child: SizedBox(height: 20)),
                  ],

                  // ── Filter chips ──────────────────────────────────────
                  SliverToBoxAdapter(
                    child: Padding(
                      padding: const EdgeInsets.fromLTRB(20, 0, 20, 10),
                      child: Row(
                        children: [
                          Text('Community Reports',
                              style: GoogleFonts.nunito(
                                  fontSize: 16, fontWeight: FontWeight.w800)),
                          const Spacer(),
                          Text(
                            '${feed.items.length} reports',
                            style: TextStyle(
                                color: Colors.grey.shade500, fontSize: 12),
                          ),
                        ],
                      ),
                    ),
                  ),
                  SliverToBoxAdapter(
                    child: _FilterChips(
                      active: feed.activeFilter,
                      onSelect: (t) =>
                          ref.read(feedProvider.notifier).applyFilter(t),
                    ),
                  ),
                  const SliverToBoxAdapter(child: SizedBox(height: 8)),

                  // ── Feed ──────────────────────────────────────────────
                  if (feed.error != null)
                    SliverToBoxAdapter(
                      child: Center(
                        child: Padding(
                          padding: const EdgeInsets.all(32),
                          child: Text(feed.error!,
                              style: TextStyle(color: Colors.grey.shade500)),
                        ),
                      ),
                    )
                  else if (feed.items.isEmpty)
                    SliverToBoxAdapter(
                      child: Center(
                        child: Padding(
                          padding: const EdgeInsets.all(48),
                          child: Column(
                            children: [
                              Icon(Icons.check_circle_outline,
                                  size: 56,
                                  color: AppTheme.safeGreen.withOpacity(0.5)),
                              const SizedBox(height: 12),
                              Text('No reports yet',
                                  style: TextStyle(
                                      color: Colors.grey.shade500,
                                      fontSize: 15)),
                            ],
                          ),
                        ),
                      ),
                    )
                  else
                    SliverList(
                      delegate: SliverChildBuilderDelegate(
                        (context, i) => Padding(
                          padding: const EdgeInsets.symmetric(
                              horizontal: 16, vertical: 4),
                          child: ReportCard(item: feed.items[i]),
                        ),
                        childCount: feed.items.length,
                      ),
                    ),

                  const SliverToBoxAdapter(child: SizedBox(height: 24)),
                ],
              ),
      ),
    );
  }

  String _shortRwf(double amount) {
    if (amount >= 1000000) return '${(amount / 1000000).toStringAsFixed(1)}M';
    if (amount >= 1000)    return '${(amount / 1000).toStringAsFixed(0)}K';
    return amount.toStringAsFixed(0);
  }
}

// ── Sub-widgets ────────────────────────────────────────────────────────────

class _StatCard extends StatelessWidget {
  final IconData icon;
  final Color color;
  final String label;
  final String value;

  const _StatCard({
    required this.icon,
    required this.color,
    required this.label,
    required this.value,
  });

  @override
  Widget build(BuildContext context) {
    return Expanded(
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 14),
        decoration: BoxDecoration(
          color: color.withOpacity(0.08),
          borderRadius: BorderRadius.circular(14),
          border: Border.all(color: color.withOpacity(0.2)),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(icon, size: 20, color: color),
            const SizedBox(height: 6),
            Text(
              value,
              style: GoogleFonts.nunito(
                fontSize: 18,
                fontWeight: FontWeight.w800,
                color: color,
              ),
            ),
            Text(label,
                style: TextStyle(fontSize: 11, color: Colors.grey.shade600)),
          ],
        ),
      ),
    );
  }
}

class _TrendingCard extends StatelessWidget {
  final dynamic t;
  const _TrendingCard({required this.t});

  @override
  Widget build(BuildContext context) {
    return Container(
      width: 180,
      margin: const EdgeInsets.only(right: 10),
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: (t.verifiedScammer ? AppTheme.dangerRed : AppTheme.suspiciousAmber)
            .withOpacity(0.08),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(
          color: (t.verifiedScammer
                  ? AppTheme.dangerRed
                  : AppTheme.suspiciousAmber)
              .withOpacity(0.25),
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Row(
            children: [
              Icon(
                t.verifiedScammer
                    ? Icons.dangerous
                    : Icons.warning_amber_rounded,
                size: 14,
                color: t.verifiedScammer
                    ? AppTheme.dangerRed
                    : AppTheme.suspiciousAmber,
              ),
              const SizedBox(width: 4),
              Text(
                t.verifiedScammer ? 'VERIFIED' : 'TRENDING',
                style: TextStyle(
                  fontSize: 10,
                  fontWeight: FontWeight.w800,
                  color: t.verifiedScammer
                      ? AppTheme.dangerRed
                      : AppTheme.suspiciousAmber,
                ),
              ),
            ],
          ),
          const SizedBox(height: 4),
          Text(
            t.phoneNumber,
            style: GoogleFonts.nunito(
                fontSize: 13, fontWeight: FontWeight.w700),
            overflow: TextOverflow.ellipsis,
          ),
          const SizedBox(height: 2),
          Text(
            '${t.recentReports} reports this week',
            style: TextStyle(fontSize: 11, color: Colors.grey.shade600),
          ),
        ],
      ),
    );
  }
}

class _FilterChips extends StatelessWidget {
  final String? active;
  final void Function(String?) onSelect;

  const _FilterChips({this.active, required this.onSelect});

  @override
  Widget build(BuildContext context) {
    final types = AppConstants.scamTypeLabels.keys.toList();
    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      padding: const EdgeInsets.symmetric(horizontal: 16),
      child: Row(
        children: [
          FilterChip(
            label: const Text('All'),
            selected: active == null,
            onSelected: (_) => onSelect(null),
          ),
          const SizedBox(width: 6),
          ...types.map((t) => Padding(
                padding: const EdgeInsets.only(right: 6),
                child: FilterChip(
                  label: Text(AppConstants.scamLabel(t)),
                  selected: active == t,
                  onSelected: (_) => onSelect(t),
                ),
              )),
        ],
      ),
    );
  }
}
