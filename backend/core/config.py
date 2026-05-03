from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    APP_NAME: str = "FraudGuard App API"
    VERSION: str = "1.0.0"

    # Database
    DATABASE_URL: str = "sqlite:///./fraudguard_app.db"

    # JWT
    SECRET_KEY: str = "change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60          # 1 hour
    REFRESH_TOKEN_EXPIRE_DAYS: int = 90

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:8081",
        "http://localhost:19006",
        "exp://localhost:8081",
        "http://localhost:5500",   # Flutter web dev
        "http://localhost:3000",
    ]

    # Admin bootstrap key (used only for POST /admin/bootstrap)
    ADMIN_API_KEY: str = "change-this-admin-key-in-production"

    # Claude AI
    CLAUDE_API_KEY: str = ""
    CLAUDE_MODEL: str = "claude-sonnet-4-6"
    # Risk score range where Claude is consulted (avoids API cost on clear-cut cases)
    CLAUDE_CONSULT_LOW: float = 0.20
    CLAUDE_CONSULT_HIGH: float = 0.75

    # Redis (optional — cache degrades gracefully if not set)
    REDIS_URL: str = ""
    REDIS_TTL_SECONDS: int = 300                   # 5 min cache for number reputation

    # OTP / PIN reset
    OTP_EXPIRE_MINUTES: int = 10
    # Set to an Africa's Talking or similar SMS gateway URL to send real OTPs.
    # When empty, the OTP is returned in the API response (dev/test mode only).
    OTP_SMS_GATEWAY_URL: str = ""
    OTP_SMS_API_KEY: str = ""
    OTP_SMS_SENDER: str = "FraudGuard"

    # Reporter trust scoring
    TRUST_SCORE_VERIFIED_BONUS: float = 0.1    # score increase when report is verified
    TRUST_SCORE_REJECTED_PENALTY: float = 0.2  # score decrease when report is rejected
    TRUST_SCORE_MIN: float = 0.1
    TRUST_SCORE_MAX: float = 2.0
    # Reports from users with trust_score below this threshold do NOT count toward auto-verify
    TRUST_SCORE_MIN_FOR_AUTO_VERIFY: float = 0.5

    # Proactive alerts — spike detection
    ALERT_SPIKE_THRESHOLD: int = 3   # reports in the window to trigger an alert
    ALERT_SPIKE_WINDOW_MINUTES: int = 60

    # Sentry (optional)
    SENTRY_DSN: str = ""

    # Firebase / FCM (optional — notifications disabled if not set)
    # Set FIREBASE_CREDENTIALS_JSON to the full service account JSON as a string,
    # OR set FIREBASE_CREDENTIALS_PATH to the path of the JSON file.
    FIREBASE_CREDENTIALS_JSON: str = ""
    FIREBASE_CREDENTIALS_PATH: str = ""

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
