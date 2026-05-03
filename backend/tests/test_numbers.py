"""
Integration tests for /api/v1/numbers/* endpoints.
"""
import pytest

SCAMMER_PHONE = "+250788777001"


class TestCheckNumber:
    def test_unknown_number_returns_status_unknown(self, client):
        resp = client.get("/api/v1/numbers/+250788000001/check")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "unknown"
        assert data["report_count"] == 0

    def test_check_does_not_require_auth(self, client):
        resp = client.get("/api/v1/numbers/+250788000002/check")
        assert resp.status_code == 200

    def test_invalid_phone_422(self, client):
        resp = client.get("/api/v1/numbers/not-a-phone/check")
        assert resp.status_code == 422


class TestReportNumber:
    def test_report_success(self, client, auth_headers):
        resp = client.post("/api/v1/numbers/report", json={
            "reported_phone": SCAMMER_PHONE,
            "scam_type": "pin_request",
            "description": "Asked for my PIN",
        }, headers=auth_headers)
        assert resp.status_code == 201

    def test_report_increments_reputation(self, client, auth_headers):
        resp = client.get(f"/api/v1/numbers/{SCAMMER_PHONE}/check")
        assert resp.status_code == 200
        assert resp.json()["report_count"] >= 1

    def test_report_requires_auth(self, client):
        resp = client.post("/api/v1/numbers/report", json={
            "reported_phone": "+250788777002",
            "scam_type": "fake_prize",
        })
        assert resp.status_code == 401

    def test_report_negative_amount_422(self, client, auth_headers):
        resp = client.post("/api/v1/numbers/report", json={
            "reported_phone": "+250788000099",
            "scam_type": "refund_scam",
            "amount_lost": -500,
        }, headers=auth_headers)
        assert resp.status_code == 422

    def test_three_reports_marks_verified_scammer(self, client):
        """After 3 reports the number should be flagged as verified scammer."""
        # Register 3 distinct users to each file a report
        phone = "+250788777003"
        for i in range(3):
            reg = client.post("/api/v1/auth/register", json={
                "phone_number": f"+250781333{i:03d}",
                "name": f"Reporter {i}",
                "pin": "1234",
            })
            assert reg.status_code == 201
            token = reg.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}
            report = client.post("/api/v1/numbers/report", json={
                "reported_phone": phone,
                "scam_type": "fake_momo_credit",
            }, headers=headers)
            assert report.status_code == 201

        rep = client.get(f"/api/v1/numbers/{phone}/check")
        assert rep.status_code == 200
        assert rep.json()["verified_scammer"] is True
        assert rep.json()["status"] == "dangerous"


class TestWatchlist:
    WATCH_PHONE = "+250788777010"

    def test_add_to_watchlist(self, client, auth_headers):
        resp = client.post(f"/api/v1/numbers/{self.WATCH_PHONE}/watch", headers=auth_headers)
        assert resp.status_code == 201

    def test_duplicate_watch_409(self, client, auth_headers):
        resp = client.post(f"/api/v1/numbers/{self.WATCH_PHONE}/watch", headers=auth_headers)
        assert resp.status_code == 409

    def test_get_watchlist(self, client, auth_headers):
        resp = client.get("/api/v1/numbers/watchlist", headers=auth_headers)
        assert resp.status_code == 200
        phones = [e["phone_number"] for e in resp.json()]
        assert self.WATCH_PHONE in phones

    def test_remove_from_watchlist(self, client, auth_headers):
        resp = client.delete(f"/api/v1/numbers/{self.WATCH_PHONE}/watch", headers=auth_headers)
        assert resp.status_code == 200

    def test_remove_nonexistent_404(self, client, auth_headers):
        resp = client.delete("/api/v1/numbers/+250788000088/watch", headers=auth_headers)
        assert resp.status_code == 404
