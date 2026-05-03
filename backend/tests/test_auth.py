"""
Integration tests for POST /api/v1/auth/* endpoints.
"""
import pytest


class TestRegister:
    def test_register_success(self, client):
        resp = client.post("/api/v1/auth/register", json={
            "phone_number": "+250781111001",
            "name": "Alice Test",
            "pin": "4321",
        })
        assert resp.status_code == 201
        data = resp.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["phone_number"] == "+250781111001"
        assert data["name"] == "Alice Test"
        assert data["is_admin"] is False

    def test_register_normalizes_local_number(self, client):
        resp = client.post("/api/v1/auth/register", json={
            "phone_number": "0781111002",   # local RW format
            "name": "Bob Test",
            "pin": "1111",
        })
        assert resp.status_code == 201
        assert resp.json()["phone_number"] == "+250781111002"

    def test_register_strips_name_whitespace(self, client):
        resp = client.post("/api/v1/auth/register", json={
            "phone_number": "+250781111003",
            "name": "  Carol  ",
            "pin": "2222",
        })
        assert resp.status_code == 201
        assert resp.json()["name"] == "Carol"

    def test_register_duplicate_phone_409(self, client, registered_user):
        resp = client.post("/api/v1/auth/register", json={
            "phone_number": "+250781000001",  # same as registered_user fixture
            "name": "Duplicate",
            "pin": "5555",
        })
        assert resp.status_code == 409

    def test_register_invalid_pin_rejected(self, client):
        resp = client.post("/api/v1/auth/register", json={
            "phone_number": "+250781111004",
            "name": "David",
            "pin": "abc",
        })
        assert resp.status_code == 422

    def test_register_short_pin_rejected(self, client):
        resp = client.post("/api/v1/auth/register", json={
            "phone_number": "+250781111005",
            "name": "Eve",
            "pin": "12",
        })
        assert resp.status_code == 422

    def test_register_invalid_phone_rejected(self, client):
        resp = client.post("/api/v1/auth/register", json={
            "phone_number": "not-a-phone",
            "name": "Frank",
            "pin": "1234",
        })
        assert resp.status_code == 422


class TestLogin:
    def test_login_success(self, client, registered_user):
        resp = client.post("/api/v1/auth/login", json={
            "phone_number": "+250781000001",
            "pin": "1234",
        })
        assert resp.status_code == 200
        assert "access_token" in resp.json()

    def test_login_wrong_pin_401(self, client):
        resp = client.post("/api/v1/auth/login", json={
            "phone_number": "+250781000001",
            "pin": "0000",
        })
        assert resp.status_code == 401

    def test_login_nonexistent_user_401(self, client):
        resp = client.post("/api/v1/auth/login", json={
            "phone_number": "+250781999999",
            "pin": "1234",
        })
        assert resp.status_code == 401


class TestMe:
    def test_get_me_authenticated(self, client, auth_headers):
        resp = client.get("/api/v1/auth/me", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["phone_number"] == "+250781000001"
        assert "user_id" in data

    def test_get_me_unauthenticated_401(self, client):
        resp = client.get("/api/v1/auth/me")
        assert resp.status_code == 401

    def test_update_me_name(self, client, auth_headers):
        resp = client.put("/api/v1/auth/me", json={"name": "Updated Name"}, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["name"] == "Updated Name"


class TestRefreshToken:
    def test_refresh_returns_new_tokens(self, client, registered_user):
        refresh_token = registered_user["refresh_token"]
        resp = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
        # The original refresh token is now rotated (consumed), new pair issued
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["refresh_token"] != refresh_token


class TestChangePin:
    def test_change_pin_success(self, client, auth_headers):
        # Register a fresh user just for PIN change test (so we don't conflict)
        reg = client.post("/api/v1/auth/register", json={
            "phone_number": "+250781222001",
            "name": "Pin Tester",
            "pin": "1234",
        })
        assert reg.status_code == 201
        token = reg.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        resp = client.post("/api/v1/auth/change-pin",
                           json={"old_pin": "1234", "new_pin": "6789"},
                           headers=headers)
        assert resp.status_code == 200

        # Verify new PIN works
        login = client.post("/api/v1/auth/login", json={
            "phone_number": "+250781222001",
            "pin": "6789",
        })
        assert login.status_code == 200

    def test_change_pin_wrong_old_pin_400(self, client, auth_headers):
        resp = client.post("/api/v1/auth/change-pin",
                           json={"old_pin": "0000", "new_pin": "5555"},
                           headers=auth_headers)
        assert resp.status_code == 400
