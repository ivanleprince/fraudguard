"""
Firebase Cloud Messaging (FCM) push notification service.
Fully optional — all functions are no-ops if Firebase credentials are not configured.
"""
import json
import os
from typing import Optional

from loguru import logger

from core.config import settings

_initialized = False
_available = False


def _init():
    global _initialized, _available
    if _initialized:
        return

    _initialized = True

    cred_json = settings.FIREBASE_CREDENTIALS_JSON.strip()
    cred_path = settings.FIREBASE_CREDENTIALS_PATH.strip()

    if not cred_json and not cred_path:
        logger.info("FCM not configured — push notifications disabled.")
        return

    try:
        import firebase_admin
        from firebase_admin import credentials

        if cred_json:
            cred_dict = json.loads(cred_json)
            cred = credentials.Certificate(cred_dict)
        else:
            if not os.path.exists(cred_path):
                logger.warning(f"Firebase credentials file not found: {cred_path}")
                return
            cred = credentials.Certificate(cred_path)

        if not firebase_admin._apps:
            firebase_admin.initialize_app(cred)

        _available = True
        logger.info("Firebase Admin SDK initialized. Push notifications enabled.")
    except ImportError:
        logger.warning("firebase-admin not installed — push notifications disabled.")
    except Exception as exc:
        logger.warning(f"Firebase init failed: {exc}")


def send_to_token(token: str, title: str, body: str, data: Optional[dict] = None):
    """Send a push notification to a single device token."""
    _init()
    if not _available:
        return

    try:
        from firebase_admin import messaging

        message = messaging.Message(
            notification=messaging.Notification(title=title, body=body),
            data={k: str(v) for k, v in (data or {}).items()},
            token=token,
            android=messaging.AndroidConfig(priority="high"),
        )
        messaging.send(message)
    except Exception as exc:
        logger.warning(f"FCM send failed for token ...{token[-6:]}: {exc}")


def notify_watchlist(phone_number: str, title: str, body: str):
    """
    Push a notification to every user who has `phone_number` on their watchlist
    and has a registered FCM token. Runs synchronously — call from a background task.
    Creates its own DB session so it is safe to call from FastAPI BackgroundTasks.
    """
    _init()
    if not _available:
        return

    from db.database import SessionLocal
    from models.app import Watchlist, User

    db = SessionLocal()
    try:
        rows = (
            db.query(User.fcm_token)
            .join(Watchlist, Watchlist.user_id == User.id)
            .filter(
                Watchlist.phone_number == phone_number,
                User.fcm_token.isnot(None),
                User.is_active == True,
            )
            .all()
        )

        for (token,) in rows:
            send_to_token(token, title, body, {"phone_number": phone_number})
    finally:
        db.close()
