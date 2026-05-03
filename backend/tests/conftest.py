"""
pytest configuration — sets up an in-memory SQLite database so tests never
touch the production file. Uses StaticPool so all connections share the same
in-memory database (required for SQLite :memory: + FastAPI TestClient).
"""
import os
import pytest

# ── Override settings BEFORE importing any app module ────────────────────────
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ.setdefault("SECRET_KEY", "test-secret-key-not-for-production")
os.environ.setdefault("REDIS_URL", "")
os.environ.setdefault("CLAUDE_API_KEY", "")
os.environ.setdefault("SENTRY_DSN", "")
os.environ.setdefault("FIREBASE_CREDENTIALS_JSON", "")
os.environ.setdefault("FIREBASE_CREDENTIALS_PATH", "")

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from db.database import Base, get_db
from main import app

# Disable rate limiting so tests are not affected by per-IP request limits.
# app.state.limiter covers the main-app limiter; route-level limiters (auth.py,
# numbers.py) each create their own Limiter instance but all share the same
# slowapi in-memory storage via the app. Setting enabled=False on each is the
# reliable way to turn them all off.
import api.routes.auth as _auth_routes
import api.routes.numbers as _numbers_routes
import api.routes.sms as _sms_routes

app.state.limiter.enabled = False
_auth_routes.limiter.enabled = False
_numbers_routes.limiter.enabled = False
_sms_routes.limiter.enabled = False

# ── In-memory test database with StaticPool ───────────────────────────────────
# StaticPool keeps a single connection alive — required for SQLite :memory:
# so all requests (and the DB override) see the same data.

test_engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

Base.metadata.create_all(bind=test_engine)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


# ── Shared test user fixtures ─────────────────────────────────────────────────

@pytest.fixture(scope="session")
def registered_user(client):
    """Register a test user and return the auth response JSON."""
    resp = client.post("/api/v1/auth/register", json={
        "phone_number": "+250781000001",
        "name": "Test User",
        "pin": "1234",
    })
    assert resp.status_code == 201
    return resp.json()


@pytest.fixture(scope="session")
def auth_headers(registered_user):
    """Bearer headers for the registered test user."""
    token = registered_user["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="session")
def admin_user(client):
    """Register a second user and manually promote to admin via DB."""
    resp = client.post("/api/v1/auth/register", json={
        "phone_number": "+250781000099",
        "name": "Admin User",
        "pin": "9999",
    })
    assert resp.status_code == 201
    data = resp.json()

    # Promote to admin directly in DB
    db = TestingSession()
    from models.app import User
    u = db.query(User).filter(User.id == data["user_id"]).first()
    u.is_admin = True
    db.commit()
    db.close()

    # Log in again so the token carries is_admin=True
    login = client.post("/api/v1/auth/login", json={
        "phone_number": "+250781000099",
        "pin": "9999",
    })
    assert login.status_code == 200
    return login.json()


@pytest.fixture(scope="session")
def admin_headers(admin_user):
    token = admin_user["access_token"]
    return {"Authorization": f"Bearer {token}"}
