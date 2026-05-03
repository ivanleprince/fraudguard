"""
Unit tests for services/sms_analyzer.py — pure regex stage, no network calls.
"""
import pytest
from services.sms_analyzer import analyze_sms, _regex_analysis


# ── _regex_analysis (stage 1) ─────────────────────────────────────────────────

class TestRegexAnalysis:
    def test_real_sender_clean_message(self):
        r = _regex_analysis("MTN", "You have received 5000 RWF. Your new balance is 12,000 RWF. TxID: 123456")
        assert r["is_real_sender"] is True
        assert r["risk_score"] < 0.30

    def test_phone_number_sender_raises_score(self):
        # Use a neutral message with no legit patterns so the phone-sender penalty isn't offset
        r = _regex_analysis("+250788123456", "Hello, please call us back")
        assert r["sender_is_phone_number"] is True
        assert r["risk_score"] >= 0.30

    def test_pin_request_pattern(self):
        r = _regex_analysis("Unknown", "Please send your PIN to confirm this transaction")
        assert "pin_request" in r["indicators"]
        assert r["risk_score"] > 0.30

    def test_fake_prize_pattern(self):
        r = _regex_analysis("WINNER", "Congratulations! You have won 500,000 RWF prize!")
        assert "fake_prize" in r["indicators"]

    def test_refund_scam_pattern(self):
        r = _regex_analysis("+250788999888", "I sent money by mistake, please reverse and send back")
        assert "refund_scam" in r["indicators"]
        assert r["risk_score"] > 0.40

    def test_legit_momo_patterns_reduce_score(self):
        r = _regex_analysis("MTNMOMO", "You have received 2000 RWF. Your new balance is 8000 RWF. Transaction id: 789")
        # Three real patterns should discount the score
        assert r["real_pattern_matches"] >= 2
        assert r["risk_score"] < 0.20

    def test_score_clamped_to_one(self):
        r = _regex_analysis(
            "+250712345678",
            "URGENT: Send your PIN immediately. You won a prize! Call back +250799123456. "
            "Your account will be suspended unless you verify your OTP now."
        )
        assert r["risk_score"] <= 1.0

    def test_score_not_negative(self):
        r = _regex_analysis("MTN", "You have received 1000 RWF. Your new balance is 5000 RWF. TxID: 111")
        assert r["risk_score"] >= 0.0


# ── analyze_sms (full pipeline, Claude disabled) ──────────────────────────────

class TestAnalyzeSms:
    def test_safe_verdict_for_real_mtn_sms(self):
        result = analyze_sms(
            sender="MTN",
            message="You have received 10,000 RWF from +250781234567. Your new balance is 25,000 RWF. TxID: ABC123"
        )
        assert result["verdict"] == "safe"
        assert result["risk_score"] < 0.30
        assert result["analysis_source"] == "regex"

    def test_fake_verdict_for_pin_request_from_phone(self):
        result = analyze_sms(
            sender="+250788555444",
            message="URGENT: Please share your PIN immediately to complete your MTN MoMo verification."
        )
        assert result["verdict"] in ("suspicious", "fake")
        assert "pin_request" in result["indicators"]

    def test_suspicious_verdict_for_unknown_sender_prize(self):
        result = analyze_sms(
            sender="FreeGift",
            message="Congratulations, you have won a prize! Call us now."
        )
        assert result["verdict"] in ("suspicious", "fake")

    def test_explanation_always_present(self):
        result = analyze_sms(sender="MTN", message="Your MoMo balance: 3000 RWF")
        assert isinstance(result["explanation"], str)
        assert len(result["explanation"]) > 0

    def test_all_expected_keys_present(self):
        result = analyze_sms(sender="MTN", message="Hello")
        expected_keys = {
            "is_real_sender", "sender_is_phone_number", "risk_score",
            "verdict", "indicators", "explanation", "analysis_source"
        }
        assert expected_keys.issubset(result.keys())

    def test_source_is_regex_when_no_claude_key(self):
        # CLAUDE_API_KEY is empty in test env so Claude is never called
        result = analyze_sms(sender="MTN", message="You have received 500 RWF. New balance: 2500 RWF.")
        assert result["analysis_source"] == "regex"
