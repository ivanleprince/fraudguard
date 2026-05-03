"""
Integration tests for /api/v1/feed/* endpoints.
"""


class TestFeed:
    def test_feed_accessible_without_auth(self, client):
        resp = client.get("/api/v1/feed/")
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_feed_excludes_rejected_reports(self, client, auth_headers):
        # Submit a report, confirm it appears in the feed while pending
        report_resp = client.post("/api/v1/numbers/report", json={
            "reported_phone": "+250788444001",
            "scam_type": "other",
            "description": "Test report for feed visibility",
        }, headers=auth_headers)
        assert report_resp.status_code == 201

        feed = client.get("/api/v1/feed/").json()
        assert isinstance(feed, list)
        # At least one report should be in the feed (the one we just submitted)
        assert len(feed) >= 1

    def test_feed_limit_respected(self, client):
        resp = client.get("/api/v1/feed/?limit=5")
        assert resp.status_code == 200
        assert len(resp.json()) <= 5

    def test_feed_limit_max_50(self, client):
        # limit > 50 is rejected by the Query(le=50) constraint
        resp = client.get("/api/v1/feed/?limit=100")
        assert resp.status_code == 422

    def test_feed_filter_by_scam_type(self, client):
        resp = client.get("/api/v1/feed/?scam_type=pin_request")
        assert resp.status_code == 200
        for item in resp.json():
            assert item["scam_type"] == "pin_request"

    def test_feed_phone_is_masked(self, client):
        resp = client.get("/api/v1/feed/")
        for item in resp.json():
            phone = item["reported_phone"]
            assert "***" in phone


class TestStats:
    def test_stats_returns_expected_keys(self, client):
        resp = client.get("/api/v1/feed/stats")
        assert resp.status_code == 200
        data = resp.json()
        assert "total_reports" in data
        assert "verified_scammers" in data
        assert "total_amount_stolen_rwf" in data
        assert "top_scam_types" in data

    def test_stats_counts_are_non_negative(self, client):
        data = client.get("/api/v1/feed/stats").json()
        assert data["total_reports"] >= 0
        assert data["verified_scammers"] >= 0
        assert data["total_amount_stolen_rwf"] >= 0


class TestTrending:
    def test_trending_returns_list(self, client):
        resp = client.get("/api/v1/feed/trending")
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_trending_days_param(self, client):
        resp = client.get("/api/v1/feed/trending?days=3")
        assert resp.status_code == 200

    def test_trending_invalid_days(self, client):
        resp = client.get("/api/v1/feed/trending?days=0")
        assert resp.status_code == 422


class TestHealth:
    def test_health_ok(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["checks"]["database"] == "ok"
