import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../core/constants.dart';
import '../../core/theme.dart';
import '../../data/api/api_client.dart';
import '../../data/api/auth_api.dart';
import '../../providers/auth_provider.dart';
import '../../services/biometric_service.dart';

class ProfileScreen extends ConsumerWidget {
  const ProfileScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final user = ref.watch(authProvider).user;
    if (user == null) return const SizedBox.shrink();

    final initials = user.name
        .trim()
        .split(' ')
        .take(2)
        .map((w) => w.isNotEmpty ? w[0].toUpperCase() : '')
        .join();

    return Scaffold(
      appBar: AppBar(title: const Text('Profile')),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          // ── Avatar ──────────────────────────────────────────────────
          Center(
            child: CircleAvatar(
              radius: 44,
              backgroundColor: AppTheme.primary.withOpacity(0.12),
              child: Text(
                initials,
                style: GoogleFonts.nunito(
                  fontSize: 28,
                  fontWeight: FontWeight.w800,
                  color: AppTheme.primary,
                ),
              ),
            ),
          ),
          const SizedBox(height: 12),
          Center(
            child: Text(
              user.name,
              style: GoogleFonts.nunito(
                  fontSize: 22, fontWeight: FontWeight.w800),
            ),
          ),
          Center(
            child: Text(
              user.phoneNumber,
              style: TextStyle(color: Colors.grey.shade600, fontSize: 14),
            ),
          ),
          if (user.isAdmin) ...[
            const SizedBox(height: 6),
            Center(
              child: Container(
                padding:
                    const EdgeInsets.symmetric(horizontal: 10, vertical: 3),
                decoration: BoxDecoration(
                  color: AppTheme.primary.withOpacity(0.10),
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Text(
                  'ADMIN',
                  style: TextStyle(
                      color: AppTheme.primary,
                      fontSize: 11,
                      fontWeight: FontWeight.w800),
                ),
              ),
            ),
          ],
          const SizedBox(height: 20),

          // ── Stats card ───────────────────────────────────────────────
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: AppTheme.primary.withOpacity(0.06),
              borderRadius: BorderRadius.circular(14),
            ),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                const Icon(Icons.flag, color: AppTheme.primary, size: 22),
                const SizedBox(width: 10),
                Text(
                  '${user.reportsCount}',
                  style: GoogleFonts.nunito(
                      fontSize: 24,
                      fontWeight: FontWeight.w800,
                      color: AppTheme.primary),
                ),
                const SizedBox(width: 6),
                Text('scammer${user.reportsCount == 1 ? '' : 's'} reported',
                    style:
                        TextStyle(color: Colors.grey.shade600, fontSize: 14)),
              ],
            ),
          ),
          const SizedBox(height: 28),

          // ── Settings ─────────────────────────────────────────────────
          Text('Settings',
              style: GoogleFonts.nunito(
                  fontSize: 13,
                  fontWeight: FontWeight.w700,
                  color: Colors.grey.shade500)),
          const SizedBox(height: 8),

          _Tile(
            icon: Icons.person_outline,
            title: 'Edit Name',
            onTap: () => _showEditName(context, ref, user.name),
          ),
          _Tile(
            icon: Icons.lock_outline,
            title: 'Change PIN',
            onTap: () => _showChangePinSheet(context),
          ),
          _BiometricTile(),
          _Tile(
            icon: Icons.send_outlined,
            title: 'Report to Authorities',
            onTap: () => context.push('/escalation'),
          ),
          const SizedBox(height: 24),

          // ── About ─────────────────────────────────────────────────────
          Text('About',
              style: GoogleFonts.nunito(
                  fontSize: 13,
                  fontWeight: FontWeight.w700,
                  color: Colors.grey.shade500)),
          const SizedBox(height: 8),
          _Tile(
            icon: Icons.info_outline,
            title: 'Version',
            trailing: Text(AppConstants.appVersion,
                style:
                    TextStyle(color: Colors.grey.shade500, fontSize: 13)),
          ),
          const SizedBox(height: 24),

          // ── Danger zone ───────────────────────────────────────────────
          Text('Danger Zone',
              style: GoogleFonts.nunito(
                  fontSize: 13,
                  fontWeight: FontWeight.w700,
                  color: Colors.grey.shade500)),
          const SizedBox(height: 8),
          _Tile(
            icon: Icons.delete_outline,
            title: 'Delete Account',
            onTap: () => _confirmDeleteAccount(context, ref),
          ),
          const SizedBox(height: 16),

          // ── Logout ────────────────────────────────────────────────────
          OutlinedButton.icon(
            onPressed: () => _confirmLogout(context, ref),
            icon: const Icon(Icons.logout, color: AppTheme.dangerRed),
            label: const Text('Sign Out',
                style: TextStyle(color: AppTheme.dangerRed)),
            style: OutlinedButton.styleFrom(
              side: BorderSide(
                  color: AppTheme.dangerRed.withOpacity(0.5)),
              minimumSize: const Size(double.infinity, 50),
            ),
          ),
        ],
      ),
    );
  }

  // ── Dialogs ──────────────────────────────────────────────────────────────

  void _showEditName(BuildContext ctx, WidgetRef ref, String current) {
    final ctr = TextEditingController(text: current);
    showDialog(
      context: ctx,
      builder: (_) => AlertDialog(
        title: const Text('Edit Name'),
        content: TextField(
          controller: ctr,
          textCapitalization: TextCapitalization.words,
          autofocus: true,
          decoration:
              const InputDecoration(hintText: 'Your full name'),
        ),
        actions: [
          TextButton(
              onPressed: () => Navigator.pop(ctx),
              child: const Text('Cancel')),
          TextButton(
            onPressed: () async {
              final name = ctr.text.trim();
              if (name.isEmpty) return;
              Navigator.pop(ctx);
              try {
                await AuthApi.updateProfile(name);
                await ref.read(authProvider.notifier).refreshProfile();
              } catch (_) {}
            },
            child: const Text('Save'),
          ),
        ],
      ),
    );
  }

  void _showChangePinSheet(BuildContext ctx) {
    showModalBottomSheet(
      context: ctx,
      isScrollControlled: true,
      shape: const RoundedRectangleBorder(
          borderRadius: BorderRadius.vertical(top: Radius.circular(20))),
      builder: (_) => const _ChangePinSheet(),
    );
  }

  void _confirmLogout(BuildContext ctx, WidgetRef ref) {
    showDialog(
      context: ctx,
      builder: (_) => AlertDialog(
        title: const Text('Sign out?'),
        content: const Text('You will need to sign in again.'),
        actions: [
          TextButton(
              onPressed: () => Navigator.pop(ctx),
              child: const Text('Cancel')),
          TextButton(
            onPressed: () {
              Navigator.pop(ctx);
              ref.read(authProvider.notifier).logout();
            },
            child: const Text('Sign Out',
                style: TextStyle(color: AppTheme.dangerRed)),
          ),
        ],
      ),
    );
  }

  void _confirmDeleteAccount(BuildContext ctx, WidgetRef ref) {
    showDialog(
      context: ctx,
      builder: (_) => AlertDialog(
        title: const Text('Delete account?'),
        content: const Text(
            'Your account and all reports associated with it will be permanently deleted. This cannot be undone.'),
        actions: [
          TextButton(
              onPressed: () => Navigator.pop(ctx),
              child: const Text('Cancel')),
          TextButton(
            onPressed: () async {
              Navigator.pop(ctx);
              await ref.read(authProvider.notifier).deleteAccount();
            },
            child: const Text('Delete',
                style: TextStyle(color: AppTheme.dangerRed)),
          ),
        ],
      ),
    );
  }
}

// ── Tile widget ────────────────────────────────────────────────────────────

class _Tile extends StatelessWidget {
  final IconData icon;
  final String title;
  final VoidCallback? onTap;
  final Widget? trailing;

  const _Tile({
    required this.icon,
    required this.title,
    this.onTap,
    this.trailing,
  });

  @override
  Widget build(BuildContext context) {
    return ListTile(
      leading: Icon(icon, color: AppTheme.primary),
      title: Text(title,
          style:
              GoogleFonts.nunito(fontWeight: FontWeight.w600, fontSize: 15)),
      trailing: trailing ??
          (onTap != null
              ? const Icon(Icons.chevron_right, color: Colors.grey)
              : null),
      onTap: onTap,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
      contentPadding:
          const EdgeInsets.symmetric(horizontal: 4, vertical: 2),
    );
  }
}

// ── Biometric toggle tile ─────────────────────────────────────────────────

class _BiometricTile extends StatefulWidget {
  const _BiometricTile();

  @override
  State<_BiometricTile> createState() => _BiometricTileState();
}

class _BiometricTileState extends State<_BiometricTile> {
  bool _available = false;
  bool _enabled   = false;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final a = await BiometricService.isAvailable();
    final e = await BiometricService.isEnabled();
    if (mounted) setState(() { _available = a; _enabled = e; });
  }

  @override
  Widget build(BuildContext context) {
    if (!_available) return const SizedBox.shrink();
    return ListTile(
      leading: const Icon(Icons.fingerprint, color: AppTheme.primary),
      title: Text('Biometric Login',
          style: GoogleFonts.nunito(fontWeight: FontWeight.w600, fontSize: 15)),
      trailing: Switch(
        value: _enabled,
        onChanged: (v) async {
          await BiometricService.setEnabled(v);
          if (mounted) setState(() => _enabled = v);
        },
        activeColor: AppTheme.primary,
      ),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
      contentPadding: const EdgeInsets.symmetric(horizontal: 4, vertical: 2),
    );
  }
}

// ── Change PIN bottom sheet ────────────────────────────────────────────────

class _ChangePinSheet extends StatefulWidget {
  const _ChangePinSheet();

  @override
  State<_ChangePinSheet> createState() => _ChangePinSheetState();
}

class _ChangePinSheetState extends State<_ChangePinSheet> {
  final _oldCtr  = TextEditingController();
  final _newCtr  = TextEditingController();
  final _new2Ctr = TextEditingController();
  final _formKey = GlobalKey<FormState>();
  bool _loading  = false;
  String? _error;
  bool _done     = false;

  @override
  void dispose() {
    _oldCtr.dispose();
    _newCtr.dispose();
    _new2Ctr.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() { _loading = true; _error = null; });
    try {
      await AuthApi.changePin(
          oldPin: _oldCtr.text, newPin: _newCtr.text);
      setState(() { _loading = false; _done = true; });
    } catch (e) {
      setState(() { _loading = false; _error = friendlyError(e); });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: EdgeInsets.fromLTRB(
          20, 20, 20, MediaQuery.of(context).viewInsets.bottom + 20),
      child: _done
          ? Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                const Icon(Icons.check_circle,
                    color: AppTheme.safeGreen, size: 48),
                const SizedBox(height: 12),
                Text('PIN changed successfully!',
                    style: GoogleFonts.nunito(
                        fontSize: 16, fontWeight: FontWeight.w700)),
                const SizedBox(height: 16),
                ElevatedButton(
                    onPressed: () => Navigator.pop(context),
                    child: const Text('Done')),
              ],
            )
          : Form(
              key: _formKey,
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('Change PIN',
                      style: GoogleFonts.nunito(
                          fontSize: 18, fontWeight: FontWeight.w800)),
                  const SizedBox(height: 16),
                  if (_error != null) ...[
                    Text(_error!,
                        style: TextStyle(
                            color: AppTheme.dangerRed, fontSize: 13)),
                    const SizedBox(height: 12),
                  ],
                  TextFormField(
                    controller: _oldCtr,
                    keyboardType: TextInputType.number,
                    obscureText: true,
                    maxLength: 6,
                    decoration: const InputDecoration(
                        labelText: 'Current PIN', counterText: ''),
                    validator: (v) =>
                        (v == null || v.length < 4) ? 'Required' : null,
                  ),
                  const SizedBox(height: 12),
                  TextFormField(
                    controller: _newCtr,
                    keyboardType: TextInputType.number,
                    obscureText: true,
                    maxLength: 6,
                    decoration: const InputDecoration(
                        labelText: 'New PIN', counterText: ''),
                    validator: (v) {
                      if (v == null || v.length < 4) {
                        return 'Must be 4–6 digits';
                      }
                      return null;
                    },
                  ),
                  const SizedBox(height: 12),
                  TextFormField(
                    controller: _new2Ctr,
                    keyboardType: TextInputType.number,
                    obscureText: true,
                    maxLength: 6,
                    decoration: const InputDecoration(
                        labelText: 'Confirm New PIN', counterText: ''),
                    validator: (v) =>
                        v != _newCtr.text ? 'PINs do not match' : null,
                  ),
                  const SizedBox(height: 20),
                  ElevatedButton(
                    onPressed: _loading ? null : _submit,
                    child: _loading
                        ? const SizedBox(
                            height: 20,
                            width: 20,
                            child: CircularProgressIndicator(
                                strokeWidth: 2, color: Colors.white),
                          )
                        : const Text('Update PIN'),
                  ),
                ],
              ),
            ),
    );
  }
}
