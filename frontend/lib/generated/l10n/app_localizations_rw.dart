// ignore: unused_import
import 'package:intl/intl.dart' as intl;
import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Kinyarwanda (`rw`).
class AppLocalizationsRw extends AppLocalizations {
  AppLocalizationsRw([String locale = 'rw']) : super(locale);

  @override
  String get appName => 'FraudGuard';

  @override
  String get tagline => 'Kurinda u Rwanda ku buriganya bwa MoMo';

  @override
  String get navHome => 'Ahabanza';

  @override
  String get navCheck => 'Genzura';

  @override
  String get navReport => 'Tanga raporo';

  @override
  String get navWatchlist => 'Urutonde';

  @override
  String get navProfile => 'Umwirondoro';

  @override
  String get loginTitle => 'Murakaza neza';

  @override
  String get loginSubtitle => 'Injira muri FraudGuard';

  @override
  String get loginPhone => 'Numero ya telefone';

  @override
  String get loginPin => 'PIN';

  @override
  String get loginButton => 'Injira';

  @override
  String get loginLoading => 'Birinjira…';

  @override
  String get loginNoAccount => 'Nta konti ufite? ';

  @override
  String get loginCreateOne => 'Fungura konti';

  @override
  String get loginForgotPin => 'Wibagiwe PIN?';

  @override
  String get loginWithBiometric => 'Injira ukoresheje biometrike';

  @override
  String get registerTitle => 'Fungura konti';

  @override
  String get registerPhone => 'Numero ya telefone';

  @override
  String get registerName => 'Amazina yose';

  @override
  String get registerPin => 'PIN (imibare 4–6)';

  @override
  String get registerConfirmPin => 'Emeza PIN';

  @override
  String get registerButton => 'Fungura konti';

  @override
  String get registerHaveAccount => 'Ufite konti? Injira';

  @override
  String get forgotPinTitle => 'Hindura PIN';

  @override
  String get forgotPinSubtitle =>
      'Twohereza kode y\'imibare 6 kuri numero yawe';

  @override
  String get forgotPinPhone => 'Numero ya telefone yanditswe';

  @override
  String get forgotPinSendButton => 'Ohereza kode';

  @override
  String get forgotPinOtp => 'Kode y\'imibare 6';

  @override
  String get forgotPinNewPin => 'PIN nshya';

  @override
  String get forgotPinConfirm => 'Emeza PIN nshya';

  @override
  String get forgotPinResetButton => 'Hindura PIN';

  @override
  String get forgotPinSuccess => 'PIN yahinduwe neza. Nyamuneka injira.';

  @override
  String forgotPinDevHint(String otp) {
    return 'Uburyo bwo kugerageza — OTP: $otp';
  }

  @override
  String get checkTitle => 'Genzura';

  @override
  String get checkSmsTab => 'Genzura SMS';

  @override
  String get checkNumberTab => 'Genzura numero';

  @override
  String get checkSmsSender => 'Uwoherereje SMS';

  @override
  String get checkSmsMessage => 'Ubutumwa bwa SMS';

  @override
  String get checkSmsHint => 'Shyira hano SMS inkontanyi…';

  @override
  String get checkAnalyzeButton => 'Genzura SMS';

  @override
  String get checkAnalyzing => 'Biragenzurwa…';

  @override
  String get checkNumberHint => '+250 7XX XXX XXX';

  @override
  String get checkNumberButton => 'Genzura numero';

  @override
  String get checkNumberChecking => 'Biragenzurwa…';

  @override
  String get checkFeedbackCorrect => 'Igisubizo ni cyo?';

  @override
  String get checkFeedbackYes => 'Yego';

  @override
  String get checkFeedbackNo => 'Oya';

  @override
  String get checkFeedbackThanks => 'Urakoze igisubizo cyawe!';

  @override
  String get checkOfflineBadge => 'Nta mutandaro — igisubizo cyabitswe';

  @override
  String get checkShareHint => 'Numero yakiriwe';

  @override
  String get reportTitle => 'Tangaza umuriganya';

  @override
  String get reportPhone => 'Numero y\'umuriganya';

  @override
  String get reportScamType => 'Ubwoko bw\'uburiganya';

  @override
  String get reportDescription => 'Ibisobanuro (byihuriwe)';

  @override
  String get reportHasSms => 'Mfite SMS y\'uburiganya';

  @override
  String get reportSmsContent => 'Shyira hano SMS y\'uburiganya…';

  @override
  String get reportAmountLost => 'Amafaranga yaburiwe mu RWF (byihuriwe)';

  @override
  String get reportButton => 'Tanga raporo';

  @override
  String get reportSubmitting => 'Biratangwa…';

  @override
  String get reportSuccess => 'Raporo yatanzwe. Urakoze kurinda umuryango!';

  @override
  String get reportMyReports => 'Raporo zanjye';

  @override
  String get watchlistTitle => 'Urutonde rwanjye';

  @override
  String get watchlistEmpty => 'Urutonde rwawe rurimo ubusa';

  @override
  String get watchlistEmptyHint =>
      'Shakisha numero mu gice cya Genzura hanyuma ukande Rinda kugira ngo uhabwe amakuru mashya.';

  @override
  String get watchlistRemove => 'Gukura mu rutonde?';

  @override
  String watchlistRemoveConfirm(String phone) {
    return 'Guhagarika kugenzura $phone?';
  }

  @override
  String get profileTitle => 'Umwirondoro';

  @override
  String get profileSettings => 'Igenamiterere';

  @override
  String get profileAbout => 'Ibyerekeye';

  @override
  String get profileEditName => 'Hindura amazina';

  @override
  String get profileChangePin => 'Hindura PIN';

  @override
  String get profileBiometric => 'Injira ukoresheje biometrike';

  @override
  String get profileBiometricEnabled => 'Byafunguwe';

  @override
  String get profileBiometricDisabled => 'Byafunzwe';

  @override
  String get profileDeleteAccount => 'Siba konti';

  @override
  String get profileDeleteConfirmTitle => 'Siba konti?';

  @override
  String get profileDeleteConfirmBody =>
      'Konti yawe izafungwa kandi amakuru yawe azasibwa. Ntishobora gusubirwaho.';

  @override
  String get profileDeleteButton => 'Siba konti';

  @override
  String get profileEscalate => 'Tangaza ku nzego z\'amategeko';

  @override
  String get profileVersion => 'Verisiyo';

  @override
  String get profileSignOut => 'Sohoka';

  @override
  String get profileSignOutConfirm => 'Gusohoka?';

  @override
  String get profileSignOutBody => 'Uzakenera gusubirayo.';

  @override
  String get escalationTitle => 'Tangaza ku nzego z\'amategeko';

  @override
  String get escalationSubtitle =>
      'Ohereza iki kibazo kuri Polisi ya Rwanda, MTN, Airtel cyangwa RURA.';

  @override
  String get escalationPhone => 'Numero y\'umuriganya';

  @override
  String get escalationAuthority => 'Ohereza kuri';

  @override
  String get escalationDescription => 'Ni iki cyabaye?';

  @override
  String get escalationAmount => 'Amafaranga yaburiwe (RWF, byihuriwe)';

  @override
  String get escalationButton => 'Ohereza';

  @override
  String get escalationSuccess =>
      'Byoherejwe. Itsinda ryacu rizabigezaho mu masaha 24.';

  @override
  String get verdictSafe => 'BIRAKWIYE';

  @override
  String get verdictSuspicious => 'BIRASHISHIKARISHA';

  @override
  String get verdictFake => 'IKIRIME';

  @override
  String get statusUnknown => 'NTIZWI';

  @override
  String get statusSuspicious => 'BIFITE INSHURO';

  @override
  String get statusDangerous => 'BITEYE INZOGI';

  @override
  String get errorRequired => 'Ngombwa';

  @override
  String get errorInvalidPhone => 'Injiza numero y\'telefone yujuje ibisabwa';

  @override
  String get errorPinLength => 'PIN igomba kuba imibare 4–6';

  @override
  String get errorPinMismatch => 'PIN ntizigana';

  @override
  String get errorGeneric => 'Habaye ikibazo. Ongera ugerageze.';

  @override
  String get errorNoNetwork =>
      'Ntishobora kugera kuri seriveri. Genzura umurongo wa interineti.';

  @override
  String get errorTimeout =>
      'Igihe cyarangiye. Genzura umurongo wa interineti.';

  @override
  String get retry => 'Ongera ugerageze';

  @override
  String get cancel => 'Hagarika';

  @override
  String get save => 'Bika';

  @override
  String get done => 'Birangoye';

  @override
  String get remove => 'Gukura';
}
