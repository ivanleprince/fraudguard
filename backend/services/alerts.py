"""
Proactive threat alert service.

Detects report spikes (many reports of the same number in a short window) and
broadcasts a Firebase push notification to all users subscribed to the
'fraud_alerts' FCM topic.

Usage:
    from services.alerts import check_and_alert
    # Call as a FastAPI background task after each new report is saved.
    background_tasks.add_task(check_and_alert, reported_phone, db_session_factory)
"""
from datetime import datetime, timedelta

from loguru import logger

from core.config import settings


def check_and_alert(phone_number: str) -> None:
    """
    Check if `phone_number` has received a spike of reports in the configured
    window. If so, send a FCM topic broadcast to all subscribed users.
    Creates its own DB session — safe to call from BackgroundTasks.
    """
    from db.database import SessionLocal
    from models.app import ScamReport

    db = SessionLocal()
    try:
        since = datetime.utcnow() - timedelta(minutes=settings.ALERT_SPIKE_WINDOW_MINUTES)
        recent_count = (
            db.query(ScamReport)
            .filter(
                ScamReport.reported_phone == phone_number,
                ScamReport.created_at >= since,
            )
            .count()
        )

        if recent_count >= settings.ALERT_SPIKE_THRESHOLD:
            logger.info(
                f"Spike detected: {phone_number} has {recent_count} reports "
                f"in the last {settings.ALERT_SPIKE_WINDOW_MINUTES} min — sending alert."
            )
            _broadcast_topic_alert(phone_number, recent_count)
    finally:
        db.close()


def _broadcast_topic_alert(phone_number: str, report_count: int) -> None:
    """Send a FCM topic message to all users subscribed to 'fraud_alerts'."""
    try:
        import firebase_admin
        from firebase_admin import messaging

        if not firebase_admin._apps:
            logger.warning("Firebase not initialised — skipping topic alert.")
            return

        # Mask phone for privacy in the notification body
        masked = phone_number[:-6] + "***" + phone_number[-3:] if len(phone_number) > 6 else phone_number

        message = messaging.Message(
            notification=messaging.Notification(
                title="⚠️ Active Scam Alert",
                body=f"Number {masked} has been reported {report_count}× in the last hour. Stay alert!",
            ),
            data={
                "type": "spike_alert",
                "phone_number": phone_number,
                "report_count": str(report_count),
            },
            topic="fraud_alerts",
            android=messaging.AndroidConfig(priority="high"),
        )

        messaging.send(message)
        logger.info(f"Topic alert sent for {phone_number}.")

    except ImportError:
        logger.warning("firebase-admin not installed — topic alert skipped.")
    except Exception as exc:
        logger.warning(f"Topic alert failed: {exc}")


def subscribe_to_alerts(fcm_token: str) -> None:
    """Subscribe a device token to the 'fraud_alerts' FCM topic."""
    try:
        import firebase_admin
        from firebase_admin import messaging

        if not firebase_admin._apps:
            return

        messaging.subscribe_to_topic([fcm_token], "fraud_alerts")
        logger.debug(f"Token ...{fcm_token[-6:]} subscribed to fraud_alerts topic.")
    except Exception as exc:
        logger.warning(f"Topic subscribe failed: {exc}")
