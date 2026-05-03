"""
Integration tests for POST /api/v1/sms/check.
"""


class TestSmsCheck:
    def test_sms_check_no_auth_required(self, client):
        """SMS check is publicly accessible — works without a token."""
        resp = client.post("/api/v1/sms/check", json={
            "sender": "MTN",
            "message": "You have received 5000 RWF. New balance: 10000 RWF. TxID: 12345",
        })
        assert resp.status_code == 200

    def test_sms_check_returns_expected_fields(self, client):
        resp = client.post("/api/v1/sms/check", json={
            "sender": "MTN",
            "message": "You have received 5000 RWF. New balance: 10000 RWF.",
        })
        data = resp.json()
        assert "verdict" in data
        assert "risk_score" in data
        assert "indicators" in data
        assert "explanation" in data
        assert data["verdict"] in ("safe", "suspicious", "fake")

    def test_sms_check_safe_for_real_mtn(self, client):
        resp = client.post("/api/v1/sms/check", json={
            "sender": "MTNMOMO",
            "message": "You have received 10000 RWF from +250781234567. Your new balance is 25000 RWF. TxID: ABC",
        })
        assert resp.status_code == 200
        assert resp.json()["verdict"] == "safe"

    def test_sms_check_fake_for_pin_request(self, client):
        resp = client.post("/api/v1/sms/check", json={
            "sender": "+250788123456",
            "message": "URGENT: Please provide your MTN PIN immediately to avoid account suspension.",
        })
        data = resp.json()
        assert data["verdict"] in ("suspicious", "fake")
        assert data["risk_score"] >= 0.30

    def test_sms_check_rejects_oversized_message(self, client):
        resp = client.post("/api/v1/sms/check", json={
            "sender": "MTN",
            "message": "A" * 2001,  # exceeds max_length=2000
        })
        assert resp.status_code == 422

    def test_sms_check_rejects_oversized_sender(self, client):
        resp = client.post("/api/v1/sms/check", json={
            "sender": "X" * 101,  # exceeds max_length=100
            "message": "Hello",
        })
        assert resp.status_code == 422

    def test_sms_check_missing_sender_422(self, client):
        resp = client.post("/api/v1/sms/check", json={"message": "Hello"})
        assert resp.status_code == 422

    def test_sms_check_missing_message_422(self, client):
        resp = client.post("/api/v1/sms/check", json={"sender": "MTN"})
        assert resp.status_code == 422
