import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:intl/intl.dart' as intl;

import 'app_localizations_en.dart';
import 'app_localizations_rw.dart';

// ignore_for_file: type=lint

/// Callers can lookup localized strings with an instance of AppLocalizations
/// returned by `AppLocalizations.of(context)`.
///
/// Applications need to include `AppLocalizations.delegate()` in their app's
/// `localizationDelegates` list, and the locales they support in the app's
/// `supportedLocales` list. For example:
///
/// ```dart
/// import 'l10n/app_localizations.dart';
///
/// return MaterialApp(
///   localizationsDelegates: AppLocalizations.localizationsDelegates,
///   supportedLocales: AppLocalizations.supportedLocales,
///   home: MyApplicationHome(),
/// );
/// ```
///
/// ## Update pubspec.yaml
///
/// Please make sure to update your pubspec.yaml to include the following
/// packages:
///
/// ```yaml
/// dependencies:
///   # Internationalization support.
///   flutter_localizations:
///     sdk: flutter
///   intl: any # Use the pinned version from flutter_localizations
///
///   # Rest of dependencies
/// ```
///
/// ## iOS Applications
///
/// iOS applications define key application metadata, including supported
/// locales, in an Info.plist file that is built into the application bundle.
/// To configure the locales supported by your app, you’ll need to edit this
/// file.
///
/// First, open your project’s ios/Runner.xcworkspace Xcode workspace file.
/// Then, in the Project Navigator, open the Info.plist file under the Runner
/// project’s Runner folder.
///
/// Next, select the Information Property List item, select Add Item from the
/// Editor menu, then select Localizations from the pop-up menu.
///
/// Select and expand the newly-created Localizations item then, for each
/// locale your application supports, add a new item and select the locale
/// you wish to add from the pop-up menu in the Value field. This list should
/// be consistent with the languages listed in the AppLocalizations.supportedLocales
/// property.
abstract class AppLocalizations {
  AppLocalizations(String locale)
      : localeName = intl.Intl.canonicalizedLocale(locale.toString());

  final String localeName;

  static AppLocalizations of(BuildContext context) {
    return Localizations.of<AppLocalizations>(context, AppLocalizations)!;
  }

  static const LocalizationsDelegate<AppLocalizations> delegate =
      _AppLocalizationsDelegate();

  /// A list of this localizations delegate along with the default localizations
  /// delegates.
  ///
  /// Returns a list of localizations delegates containing this delegate along with
  /// GlobalMaterialLocalizations.delegate, GlobalCupertinoLocalizations.delegate,
  /// and GlobalWidgetsLocalizations.delegate.
  ///
  /// Additional delegates can be added by appending to this list in
  /// MaterialApp. This list does not have to be used at all if a custom list
  /// of delegates is preferred or required.
  static const List<LocalizationsDelegate<dynamic>> localizationsDelegates =
      <LocalizationsDelegate<dynamic>>[
    delegate,
    GlobalMaterialLocalizations.delegate,
    GlobalCupertinoLocalizations.delegate,
    GlobalWidgetsLocalizations.delegate,
  ];

  /// A list of this localizations delegate's supported locales.
  static const List<Locale> supportedLocales = <Locale>[
    Locale('en'),
    Locale('rw')
  ];

  /// No description provided for @appName.
  ///
  /// In en, this message translates to:
  /// **'FraudGuard'**
  String get appName;

  /// No description provided for @tagline.
  ///
  /// In en, this message translates to:
  /// **'Protecting Rwanda from MoMo fraud'**
  String get tagline;

  /// No description provided for @navHome.
  ///
  /// In en, this message translates to:
  /// **'Home'**
  String get navHome;

  /// No description provided for @navCheck.
  ///
  /// In en, this message translates to:
  /// **'Check'**
  String get navCheck;

  /// No description provided for @navReport.
  ///
  /// In en, this message translates to:
  /// **'Report'**
  String get navReport;

  /// No description provided for @navWatchlist.
  ///
  /// In en, this message translates to:
  /// **'Watchlist'**
  String get navWatchlist;

  /// No description provided for @navProfile.
  ///
  /// In en, this message translates to:
  /// **'Profile'**
  String get navProfile;

  /// No description provided for @loginTitle.
  ///
  /// In en, this message translates to:
  /// **'Welcome back'**
  String get loginTitle;

  /// No description provided for @loginSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Sign in to FraudGuard'**
  String get loginSubtitle;

  /// No description provided for @loginPhone.
  ///
  /// In en, this message translates to:
  /// **'Phone Number'**
  String get loginPhone;

  /// No description provided for @loginPin.
  ///
  /// In en, this message translates to:
  /// **'PIN'**
  String get loginPin;

  /// No description provided for @loginButton.
  ///
  /// In en, this message translates to:
  /// **'Sign In'**
  String get loginButton;

  /// No description provided for @loginLoading.
  ///
  /// In en, this message translates to:
  /// **'Signing in…'**
  String get loginLoading;

  /// No description provided for @loginNoAccount.
  ///
  /// In en, this message translates to:
  /// **'Don\'t have an account? '**
  String get loginNoAccount;

  /// No description provided for @loginCreateOne.
  ///
  /// In en, this message translates to:
  /// **'Create one'**
  String get loginCreateOne;

  /// No description provided for @loginForgotPin.
  ///
  /// In en, this message translates to:
  /// **'Forgot PIN?'**
  String get loginForgotPin;

  /// No description provided for @loginWithBiometric.
  ///
  /// In en, this message translates to:
  /// **'Sign in with biometrics'**
  String get loginWithBiometric;

  /// No description provided for @registerTitle.
  ///
  /// In en, this message translates to:
  /// **'Create Account'**
  String get registerTitle;

  /// No description provided for @registerPhone.
  ///
  /// In en, this message translates to:
  /// **'Phone Number'**
  String get registerPhone;

  /// No description provided for @registerName.
  ///
  /// In en, this message translates to:
  /// **'Full Name'**
  String get registerName;

  /// No description provided for @registerPin.
  ///
  /// In en, this message translates to:
  /// **'PIN (4–6 digits)'**
  String get registerPin;

  /// No description provided for @registerConfirmPin.
  ///
  /// In en, this message translates to:
  /// **'Confirm PIN'**
  String get registerConfirmPin;

  /// No description provided for @registerButton.
  ///
  /// In en, this message translates to:
  /// **'Create Account'**
  String get registerButton;

  /// No description provided for @registerHaveAccount.
  ///
  /// In en, this message translates to:
  /// **'Already have an account? Sign in'**
  String get registerHaveAccount;

  /// No description provided for @forgotPinTitle.
  ///
  /// In en, this message translates to:
  /// **'Reset PIN'**
  String get forgotPinTitle;

  /// No description provided for @forgotPinSubtitle.
  ///
  /// In en, this message translates to:
  /// **'We\'ll send a 6-digit code to your registered number'**
  String get forgotPinSubtitle;

  /// No description provided for @forgotPinPhone.
  ///
  /// In en, this message translates to:
  /// **'Registered Phone Number'**
  String get forgotPinPhone;

  /// No description provided for @forgotPinSendButton.
  ///
  /// In en, this message translates to:
  /// **'Send Code'**
  String get forgotPinSendButton;

  /// No description provided for @forgotPinOtp.
  ///
  /// In en, this message translates to:
  /// **'6-Digit Code'**
  String get forgotPinOtp;

  /// No description provided for @forgotPinNewPin.
  ///
  /// In en, this message translates to:
  /// **'New PIN'**
  String get forgotPinNewPin;

  /// No description provided for @forgotPinConfirm.
  ///
  /// In en, this message translates to:
  /// **'Confirm New PIN'**
  String get forgotPinConfirm;

  /// No description provided for @forgotPinResetButton.
  ///
  /// In en, this message translates to:
  /// **'Reset PIN'**
  String get forgotPinResetButton;

  /// No description provided for @forgotPinSuccess.
  ///
  /// In en, this message translates to:
  /// **'PIN reset successfully. Please sign in.'**
  String get forgotPinSuccess;

  /// No description provided for @forgotPinDevHint.
  ///
  /// In en, this message translates to:
  /// **'Dev mode — OTP: {otp}'**
  String forgotPinDevHint(String otp);

  /// No description provided for @checkTitle.
  ///
  /// In en, this message translates to:
  /// **'Check'**
  String get checkTitle;

  /// No description provided for @checkSmsTab.
  ///
  /// In en, this message translates to:
  /// **'Check SMS'**
  String get checkSmsTab;

  /// No description provided for @checkNumberTab.
  ///
  /// In en, this message translates to:
  /// **'Check Number'**
  String get checkNumberTab;

  /// No description provided for @checkSmsSender.
  ///
  /// In en, this message translates to:
  /// **'SMS Sender'**
  String get checkSmsSender;

  /// No description provided for @checkSmsMessage.
  ///
  /// In en, this message translates to:
  /// **'SMS Message'**
  String get checkSmsMessage;

  /// No description provided for @checkSmsHint.
  ///
  /// In en, this message translates to:
  /// **'Paste the suspicious SMS here…'**
  String get checkSmsHint;

  /// No description provided for @checkAnalyzeButton.
  ///
  /// In en, this message translates to:
  /// **'Analyze SMS'**
  String get checkAnalyzeButton;

  /// No description provided for @checkAnalyzing.
  ///
  /// In en, this message translates to:
  /// **'Analyzing…'**
  String get checkAnalyzing;

  /// No description provided for @checkNumberHint.
  ///
  /// In en, this message translates to:
  /// **'+250 7XX XXX XXX'**
  String get checkNumberHint;

  /// No description provided for @checkNumberButton.
  ///
  /// In en, this message translates to:
  /// **'Check Number'**
  String get checkNumberButton;

  /// No description provided for @checkNumberChecking.
  ///
  /// In en, this message translates to:
  /// **'Checking…'**
  String get checkNumberChecking;

  /// No description provided for @checkFeedbackCorrect.
  ///
  /// In en, this message translates to:
  /// **'Correct verdict?'**
  String get checkFeedbackCorrect;

  /// No description provided for @checkFeedbackYes.
  ///
  /// In en, this message translates to:
  /// **'Yes'**
  String get checkFeedbackYes;

  /// No description provided for @checkFeedbackNo.
  ///
  /// In en, this message translates to:
  /// **'No'**
  String get checkFeedbackNo;

  /// No description provided for @checkFeedbackThanks.
  ///
  /// In en, this message translates to:
  /// **'Thanks for your feedback!'**
  String get checkFeedbackThanks;

  /// No description provided for @checkOfflineBadge.
  ///
  /// In en, this message translates to:
  /// **'Offline — cached result'**
  String get checkOfflineBadge;

  /// No description provided for @checkShareHint.
  ///
  /// In en, this message translates to:
  /// **'Number received via share'**
  String get checkShareHint;

  /// No description provided for @reportTitle.
  ///
  /// In en, this message translates to:
  /// **'Report a Scammer'**
  String get reportTitle;

  /// No description provided for @reportPhone.
  ///
  /// In en, this message translates to:
  /// **'Scammer\'s Phone Number'**
  String get reportPhone;

  /// No description provided for @reportScamType.
  ///
  /// In en, this message translates to:
  /// **'Type of Scam'**
  String get reportScamType;

  /// No description provided for @reportDescription.
  ///
  /// In en, this message translates to:
  /// **'Description (optional)'**
  String get reportDescription;

  /// No description provided for @reportHasSms.
  ///
  /// In en, this message translates to:
  /// **'I have the scam SMS to share'**
  String get reportHasSms;

  /// No description provided for @reportSmsContent.
  ///
  /// In en, this message translates to:
  /// **'Paste the scam SMS here…'**
  String get reportSmsContent;

  /// No description provided for @reportAmountLost.
  ///
  /// In en, this message translates to:
  /// **'Amount Lost in RWF (optional)'**
  String get reportAmountLost;

  /// No description provided for @reportButton.
  ///
  /// In en, this message translates to:
  /// **'Submit Report'**
  String get reportButton;

  /// No description provided for @reportSubmitting.
  ///
  /// In en, this message translates to:
  /// **'Submitting…'**
  String get reportSubmitting;

  /// No description provided for @reportSuccess.
  ///
  /// In en, this message translates to:
  /// **'Report submitted. Thank you for protecting the community!'**
  String get reportSuccess;

  /// No description provided for @reportMyReports.
  ///
  /// In en, this message translates to:
  /// **'My Reports'**
  String get reportMyReports;

  /// No description provided for @watchlistTitle.
  ///
  /// In en, this message translates to:
  /// **'My Watchlist'**
  String get watchlistTitle;

  /// No description provided for @watchlistEmpty.
  ///
  /// In en, this message translates to:
  /// **'Your watchlist is empty'**
  String get watchlistEmpty;

  /// No description provided for @watchlistEmptyHint.
  ///
  /// In en, this message translates to:
  /// **'Search for a number in the Check tab and tap Watch to get notified about new reports.'**
  String get watchlistEmptyHint;

  /// No description provided for @watchlistRemove.
  ///
  /// In en, this message translates to:
  /// **'Remove from watchlist?'**
  String get watchlistRemove;

  /// No description provided for @watchlistRemoveConfirm.
  ///
  /// In en, this message translates to:
  /// **'Stop watching {phone}?'**
  String watchlistRemoveConfirm(String phone);

  /// No description provided for @profileTitle.
  ///
  /// In en, this message translates to:
  /// **'Profile'**
  String get profileTitle;

  /// No description provided for @profileSettings.
  ///
  /// In en, this message translates to:
  /// **'Settings'**
  String get profileSettings;

  /// No description provided for @profileAbout.
  ///
  /// In en, this message translates to:
  /// **'About'**
  String get profileAbout;

  /// No description provided for @profileEditName.
  ///
  /// In en, this message translates to:
  /// **'Edit Name'**
  String get profileEditName;

  /// No description provided for @profileChangePin.
  ///
  /// In en, this message translates to:
  /// **'Change PIN'**
  String get profileChangePin;

  /// No description provided for @profileBiometric.
  ///
  /// In en, this message translates to:
  /// **'Biometric Login'**
  String get profileBiometric;

  /// No description provided for @profileBiometricEnabled.
  ///
  /// In en, this message translates to:
  /// **'Enabled'**
  String get profileBiometricEnabled;

  /// No description provided for @profileBiometricDisabled.
  ///
  /// In en, this message translates to:
  /// **'Disabled'**
  String get profileBiometricDisabled;

  /// No description provided for @profileDeleteAccount.
  ///
  /// In en, this message translates to:
  /// **'Delete Account'**
  String get profileDeleteAccount;

  /// No description provided for @profileDeleteConfirmTitle.
  ///
  /// In en, this message translates to:
  /// **'Delete account?'**
  String get profileDeleteConfirmTitle;

  /// No description provided for @profileDeleteConfirmBody.
  ///
  /// In en, this message translates to:
  /// **'Your account will be deactivated and your data anonymised. This cannot be undone.'**
  String get profileDeleteConfirmBody;

  /// No description provided for @profileDeleteButton.
  ///
  /// In en, this message translates to:
  /// **'Delete Account'**
  String get profileDeleteButton;

  /// No description provided for @profileEscalate.
  ///
  /// In en, this message translates to:
  /// **'Report to Authorities'**
  String get profileEscalate;

  /// No description provided for @profileVersion.
  ///
  /// In en, this message translates to:
  /// **'Version'**
  String get profileVersion;

  /// No description provided for @profileSignOut.
  ///
  /// In en, this message translates to:
  /// **'Sign Out'**
  String get profileSignOut;

  /// No description provided for @profileSignOutConfirm.
  ///
  /// In en, this message translates to:
  /// **'Sign out?'**
  String get profileSignOutConfirm;

  /// No description provided for @profileSignOutBody.
  ///
  /// In en, this message translates to:
  /// **'You will need to sign in again.'**
  String get profileSignOutBody;

  /// No description provided for @escalationTitle.
  ///
  /// In en, this message translates to:
  /// **'Report to Authorities'**
  String get escalationTitle;

  /// No description provided for @escalationSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Formally submit this case to the Rwanda National Police, MTN, Airtel or RURA.'**
  String get escalationSubtitle;

  /// No description provided for @escalationPhone.
  ///
  /// In en, this message translates to:
  /// **'Scammer\'s Phone Number'**
  String get escalationPhone;

  /// No description provided for @escalationAuthority.
  ///
  /// In en, this message translates to:
  /// **'Escalate to'**
  String get escalationAuthority;

  /// No description provided for @escalationDescription.
  ///
  /// In en, this message translates to:
  /// **'What happened?'**
  String get escalationDescription;

  /// No description provided for @escalationAmount.
  ///
  /// In en, this message translates to:
  /// **'Amount Lost (RWF, optional)'**
  String get escalationAmount;

  /// No description provided for @escalationButton.
  ///
  /// In en, this message translates to:
  /// **'Submit Escalation'**
  String get escalationButton;

  /// No description provided for @escalationSuccess.
  ///
  /// In en, this message translates to:
  /// **'Escalation submitted. Our team will forward this within 24 hours.'**
  String get escalationSuccess;

  /// No description provided for @verdictSafe.
  ///
  /// In en, this message translates to:
  /// **'SAFE'**
  String get verdictSafe;

  /// No description provided for @verdictSuspicious.
  ///
  /// In en, this message translates to:
  /// **'SUSPICIOUS'**
  String get verdictSuspicious;

  /// No description provided for @verdictFake.
  ///
  /// In en, this message translates to:
  /// **'FAKE'**
  String get verdictFake;

  /// No description provided for @statusUnknown.
  ///
  /// In en, this message translates to:
  /// **'UNKNOWN'**
  String get statusUnknown;

  /// No description provided for @statusSuspicious.
  ///
  /// In en, this message translates to:
  /// **'SUSPICIOUS'**
  String get statusSuspicious;

  /// No description provided for @statusDangerous.
  ///
  /// In en, this message translates to:
  /// **'DANGEROUS'**
  String get statusDangerous;

  /// No description provided for @errorRequired.
  ///
  /// In en, this message translates to:
  /// **'Required'**
  String get errorRequired;

  /// No description provided for @errorInvalidPhone.
  ///
  /// In en, this message translates to:
  /// **'Enter a valid phone number'**
  String get errorInvalidPhone;

  /// No description provided for @errorPinLength.
  ///
  /// In en, this message translates to:
  /// **'PIN must be 4–6 digits'**
  String get errorPinLength;

  /// No description provided for @errorPinMismatch.
  ///
  /// In en, this message translates to:
  /// **'PINs do not match'**
  String get errorPinMismatch;

  /// No description provided for @errorGeneric.
  ///
  /// In en, this message translates to:
  /// **'Something went wrong. Please try again.'**
  String get errorGeneric;

  /// No description provided for @errorNoNetwork.
  ///
  /// In en, this message translates to:
  /// **'Cannot reach the server. Check your network.'**
  String get errorNoNetwork;

  /// No description provided for @errorTimeout.
  ///
  /// In en, this message translates to:
  /// **'Connection timed out. Check your internet.'**
  String get errorTimeout;

  /// No description provided for @retry.
  ///
  /// In en, this message translates to:
  /// **'Retry'**
  String get retry;

  /// No description provided for @cancel.
  ///
  /// In en, this message translates to:
  /// **'Cancel'**
  String get cancel;

  /// No description provided for @save.
  ///
  /// In en, this message translates to:
  /// **'Save'**
  String get save;

  /// No description provided for @done.
  ///
  /// In en, this message translates to:
  /// **'Done'**
  String get done;

  /// No description provided for @remove.
  ///
  /// In en, this message translates to:
  /// **'Remove'**
  String get remove;
}

class _AppLocalizationsDelegate
    extends LocalizationsDelegate<AppLocalizations> {
  const _AppLocalizationsDelegate();

  @override
  Future<AppLocalizations> load(Locale locale) {
    return SynchronousFuture<AppLocalizations>(lookupAppLocalizations(locale));
  }

  @override
  bool isSupported(Locale locale) =>
      <String>['en', 'rw'].contains(locale.languageCode);

  @override
  bool shouldReload(_AppLocalizationsDelegate old) => false;
}

AppLocalizations lookupAppLocalizations(Locale locale) {
  // Lookup logic when only language code is specified.
  switch (locale.languageCode) {
    case 'en':
      return AppLocalizationsEn();
    case 'rw':
      return AppLocalizationsRw();
  }

  throw FlutterError(
      'AppLocalizations.delegate failed to load unsupported locale "$locale". This is likely '
      'an issue with the localizations generation tool. Please file an issue '
      'on GitHub with a reproducible sample app and the gen-l10n configuration '
      'that was used.');
}
