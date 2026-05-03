// ignore: unused_import
import 'package:intl/intl.dart' as intl;
import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for English (`en`).
class AppLocalizationsEn extends AppLocalizations {
  AppLocalizationsEn([String locale = 'en']) : super(locale);

  @override
  String get appName => 'FraudGuard';

  @override
  String get tagline => 'Protecting Rwanda from MoMo fraud';

  @override
  String get navHome => 'Home';

  @override
  String get navCheck => 'Check';

  @override
  String get navReport => 'Report';

  @override
  String get navWatchlist => 'Watchlist';

  @override
  String get navProfile => 'Profile';

  @override
  String get loginTitle => 'Welcome back';

  @override
  String get loginSubtitle => 'Sign in to FraudGuard';

  @override
  String get loginPhone => 'Phone Number';

  @override
  String get loginPin => 'PIN';

  @override
  String get loginButton => 'Sign In';

  @override
  String get loginLoading => 'Signing in…';

  @override
  String get loginNoAccount => 'Don\'t have an account? ';

  @override
  String get loginCreateOne => 'Create one';

  @override
  String get loginForgotPin => 'Forgot PIN?';

  @override
  String get loginWithBiometric => 'Sign in with biometrics';

  @override
  String get registerTitle => 'Create Account';

  @override
  String get registerPhone => 'Phone Number';

  @override
  String get registerName => 'Full Name';

  @override
  String get registerPin => 'PIN (4–6 digits)';

  @override
  String get registerConfirmPin => 'Confirm PIN';

  @override
  String get registerButton => 'Create Account';

  @override
  String get registerHaveAccount => 'Already have an account? Sign in';

  @override
  String get forgotPinTitle => 'Reset PIN';

  @override
  String get forgotPinSubtitle =>
      'We\'ll send a 6-digit code to your registered number';

  @override
  String get forgotPinPhone => 'Registered Phone Number';

  @override
  String get forgotPinSendButton => 'Send Code';

  @override
  String get forgotPinOtp => '6-Digit Code';

  @override
  String get forgotPinNewPin => 'New PIN';

  @override
  String get forgotPinConfirm => 'Confirm New PIN';

  @override
  String get forgotPinResetButton => 'Reset PIN';

  @override
  String get forgotPinSuccess => 'PIN reset successfully. Please sign in.';

  @override
  String forgotPinDevHint(String otp) {
    return 'Dev mode — OTP: $otp';
  }

  @override
  String get checkTitle => 'Check';

  @override
  String get checkSmsTab => 'Check SMS';

  @override
  String get checkNumberTab => 'Check Number';

  @override
  String get checkSmsSender => 'SMS Sender';

  @override
  String get checkSmsMessage => 'SMS Message';

  @override
  String get checkSmsHint => 'Paste the suspicious SMS here…';

  @override
  String get checkAnalyzeButton => 'Analyze SMS';

  @override
  String get checkAnalyzing => 'Analyzing…';

  @override
  String get checkNumberHint => '+250 7XX XXX XXX';

  @override
  String get checkNumberButton => 'Check Number';

  @override
  String get checkNumberChecking => 'Checking…';

  @override
  String get checkFeedbackCorrect => 'Correct verdict?';

  @override
  String get checkFeedbackYes => 'Yes';

  @override
  String get checkFeedbackNo => 'No';

  @override
  String get checkFeedbackThanks => 'Thanks for your feedback!';

  @override
  String get checkOfflineBadge => 'Offline — cached result';

  @override
  String get checkShareHint => 'Number received via share';

  @override
  String get reportTitle => 'Report a Scammer';

  @override
  String get reportPhone => 'Scammer\'s Phone Number';

  @override
  String get reportScamType => 'Type of Scam';

  @override
  String get reportDescription => 'Description (optional)';

  @override
  String get reportHasSms => 'I have the scam SMS to share';

  @override
  String get reportSmsContent => 'Paste the scam SMS here…';

  @override
  String get reportAmountLost => 'Amount Lost in RWF (optional)';

  @override
  String get reportButton => 'Submit Report';

  @override
  String get reportSubmitting => 'Submitting…';

  @override
  String get reportSuccess =>
      'Report submitted. Thank you for protecting the community!';

  @override
  String get reportMyReports => 'My Reports';

  @override
  String get watchlistTitle => 'My Watchlist';

  @override
  String get watchlistEmpty => 'Your watchlist is empty';

  @override
  String get watchlistEmptyHint =>
      'Search for a number in the Check tab and tap Watch to get notified about new reports.';

  @override
  String get watchlistRemove => 'Remove from watchlist?';

  @override
  String watchlistRemoveConfirm(String phone) {
    return 'Stop watching $phone?';
  }

  @override
  String get profileTitle => 'Profile';

  @override
  String get profileSettings => 'Settings';

  @override
  String get profileAbout => 'About';

  @override
  String get profileEditName => 'Edit Name';

  @override
  String get profileChangePin => 'Change PIN';

  @override
  String get profileBiometric => 'Biometric Login';

  @override
  String get profileBiometricEnabled => 'Enabled';

  @override
  String get profileBiometricDisabled => 'Disabled';

  @override
  String get profileDeleteAccount => 'Delete Account';

  @override
  String get profileDeleteConfirmTitle => 'Delete account?';

  @override
  String get profileDeleteConfirmBody =>
      'Your account will be deactivated and your data anonymised. This cannot be undone.';

  @override
  String get profileDeleteButton => 'Delete Account';

  @override
  String get profileEscalate => 'Report to Authorities';

  @override
  String get profileVersion => 'Version';

  @override
  String get profileSignOut => 'Sign Out';

  @override
  String get profileSignOutConfirm => 'Sign out?';

  @override
  String get profileSignOutBody => 'You will need to sign in again.';

  @override
  String get escalationTitle => 'Report to Authorities';

  @override
  String get escalationSubtitle =>
      'Formally submit this case to the Rwanda National Police, MTN, Airtel or RURA.';

  @override
  String get escalationPhone => 'Scammer\'s Phone Number';

  @override
  String get escalationAuthority => 'Escalate to';

  @override
  String get escalationDescription => 'What happened?';

  @override
  String get escalationAmount => 'Amount Lost (RWF, optional)';

  @override
  String get escalationButton => 'Submit Escalation';

  @override
  String get escalationSuccess =>
      'Escalation submitted. Our team will forward this within 24 hours.';

  @override
  String get verdictSafe => 'SAFE';

  @override
  String get verdictSuspicious => 'SUSPICIOUS';

  @override
  String get verdictFake => 'FAKE';

  @override
  String get statusUnknown => 'UNKNOWN';

  @override
  String get statusSuspicious => 'SUSPICIOUS';

  @override
  String get statusDangerous => 'DANGEROUS';

  @override
  String get errorRequired => 'Required';

  @override
  String get errorInvalidPhone => 'Enter a valid phone number';

  @override
  String get errorPinLength => 'PIN must be 4–6 digits';

  @override
  String get errorPinMismatch => 'PINs do not match';

  @override
  String get errorGeneric => 'Something went wrong. Please try again.';

  @override
  String get errorNoNetwork => 'Cannot reach the server. Check your network.';

  @override
  String get errorTimeout => 'Connection timed out. Check your internet.';

  @override
  String get retry => 'Retry';

  @override
  String get cancel => 'Cancel';

  @override
  String get save => 'Save';

  @override
  String get done => 'Done';

  @override
  String get remove => 'Remove';
}
