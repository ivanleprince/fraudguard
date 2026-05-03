import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:intl/intl.dart';

import '../core/theme.dart';
import '../data/models/feed_models.dart';
import 'scam_type_chip.dart';

class ReportCard extends StatelessWidget {
  final FeedItem item;
  const ReportCard({super.key, required this.item});

  String _timeAgo(DateTime dt) {
    final diff = DateTime.now().difference(dt);
    if (diff.inDays >= 30) return DateFormat('MMM d').format(dt);
    if (diff.inDays >   0) return '${diff.inDays}d ago';
    if (diff.inHours >  0) return '${diff.inHours}h ago';
    if (diff.inMinutes > 0) return '${diff.inMinutes}m ago';
    return 'just now';
  }

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Header row
            Row(
              children: [
                Expanded(
                  child: Text(
                    item.reportedPhone,
                    style: GoogleFonts.nunito(
                      fontSize: 15,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ),
                Text(
                  _timeAgo(item.createdAt),
                  style: TextStyle(
                    fontSize: 12,
                    color: Colors.grey.shade500,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 8),

            // Scam type chip
            ScamTypeChip(scamType: item.scamType),

            // Description
            if (item.description != null && item.description!.isNotEmpty) ...[
              const SizedBox(height: 8),
              Text(
                item.description!,
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
                style: TextStyle(
                  fontSize: 13,
                  color: Colors.grey.shade700,
                  height: 1.4,
                ),
              ),
            ],

            const SizedBox(height: 10),

            // Footer row: amount + upvotes
            Row(
              children: [
                if (item.amountLost != null && item.amountLost! > 0) ...[
                  Icon(Icons.money_off,
                      size: 14, color: AppTheme.dangerRed),
                  const SizedBox(width: 4),
                  Text(
                    'RWF ${NumberFormat('#,###').format(item.amountLost!.toInt())} lost',
                    style: TextStyle(
                      fontSize: 12,
                      color: AppTheme.dangerRed,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  const Spacer(),
                ] else
                  const Spacer(),
                Icon(Icons.thumb_up_alt_outlined,
                    size: 14, color: Colors.grey.shade400),
                const SizedBox(width: 4),
                Text(
                  '${item.upvotes}',
                  style: TextStyle(
                      fontSize: 12, color: Colors.grey.shade500),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
