from fastapi import APIRouter, Depends, HTTPException, Request, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime, timedelta
from slowapi import Limiter
from slowapi.util import get_remote_address
import phonenumbers

from db.database import get_db
from models.app import ScamReport, NumberReputation, ScamType, ReportStatus, User, Watchlist, EscalationReport
from core.config import settings
from core.security import get_current_user, get_optional_user
from services import cache, notifications
from services.alerts import check_and_alert

limiter = Limiter(key_func=get_remote_address)
router = APIRouter(prefix="/numbers", tags=["Numbers"])

_REPUTATION_CACHE_PREFIX = "reputation:"


def _normalize_phone(phone: str) -> str:
    try:
        parsed = phonenumbers.parse(phone, "RW")
        if phonenumbers.is_valid_number(parsed):
            return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
    except phonenumbers.NumberParseException:
        pass
    raise ValueError("Invalid phone number format. Use E.164 e.g. +250781234567")


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class ReportRequest(BaseModel):
    reported_phone: str
    scam_type: ScamType
    description: Optional[str] = None
    sms_content: Optional[str] = None
    amount_lost: Optional[float] = None

    @field_validator("reported_phone")
    @classmethod
    def validate_phone(cls, v):
        return _normalize_phone(v)

    @field_validator("amount_lost")
    @classmethod
    def validate_amount(cls, v):
        if v is not None and v < 0:
            raise ValueError("amount_lost cannot be negative")
        return v


class EscalationRequest(BaseModel):
    phone_number: str
    escalated_to: str          # RNP | MTN | Airtel | RURA
    description: Optional[str] = None
    amount_lost: Optional[float] = None
    scam_report_id: Optional[str] = None

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v):
        return _normalize_phone(v)

    @field_validator("escalated_to")
    @classmethod
    def validate_authority(cls, v):
        allowed = {"RNP", "MTN", "Airtel", "RURA"}
        if v not in allowed:
            raise ValueError(f"escalated_to must be one of: {', '.join(allowed)}")
        return v


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _reputation_payload(phone: str, rep) -> dict:
    if not rep or rep.report_count == 0:
        return {
            "phone_number": phone,
            "status": "unknown",
            "report_count": 0,
            "verified_scammer": False,
            "most_common_scam": None,
            "total_amount_stolen": 0,
            "last_reported_at": None,
            "message": "No reports found for this number. Stay cautious.",
        }

    if rep.verified_scammer or rep.report_count >= 3:
        status = "dangerous"
        message = (
            f"⚠️ DANGER: This number has been reported {rep.report_count} time(s) for fraud. "
            "Do NOT trust calls or messages from this number."
        )
    else:
        status = "suspicious"
        message = f"This number has been reported {rep.report_count} time(s) as suspicious. Be careful."

    return {
        "phone_number": phone,
        "status": status,
        "report_count": rep.report_count,
        "verified_scammer": rep.verified_scammer,
        "most_common_scam": rep.most_common_scam,
        "total_amount_stolen": rep.total_amount_stolen,
        "last_reported_at": rep.last_reported_at,
        "message": message,
    }


def _recalc_most_common(db: Session, phone: str):
    top = (
        db.query(ScamReport.scam_type, func.count(ScamReport.id).label("cnt"))
        .filter(
            ScamReport.reported_phone == phone,
            ScamReport.status != ReportStatus.rejected,
        )
        .group_by(ScamReport.scam_type)
        .order_by(func.count(ScamReport.id).desc())
        .first()
    )
    return top.scam_type if top else None


def _detect_velocity_abuse(db: Session, phone: str, reporter_id: str) -> bool:
    """
    Return True if the same number has been reported by many different users
    in a very short window — potential coordinated false-report attack.
    Threshold: ALERT_SPIKE_THRESHOLD distinct reporters in ALERT_SPIKE_WINDOW_MINUTES.
    """
    since = datetime.utcnow() - timedelta(minutes=settings.ALERT_SPIKE_WINDOW_MINUTES)
    distinct_reporters = (
        db.query(func.count(ScamReport.reporter_id.distinct()))
        .filter(
            ScamReport.reported_phone == phone,
            ScamReport.created_at >= since,
            ScamReport.reporter_id != reporter_id,
        )
        .scalar() or 0
    )
    return distinct_reporters >= (settings.ALERT_SPIKE_THRESHOLD * 3)


def _get_reporter_trust(db: Session, user_id: str) -> float:
    user = db.query(User).filter(User.id == user_id).first()
    return user.trust_score if user and user.trust_score else 1.0


# ---------------------------------------------------------------------------
# Routes — check & report
# ---------------------------------------------------------------------------

@router.get("/verified-scammers")
async def sync_verified_scammers(db: Session = Depends(get_db)):
    """
    Returns all verified scammer phone numbers for offline device caching.
    No auth required — this is public data. Used by the mobile app to build
    a local cache for instant lookups without network.
    """
    rows = (
        db.query(NumberReputation.phone_number, NumberReputation.most_common_scam)
        .filter(NumberReputation.verified_scammer == True)
        .all()
    )
    return {
        "count": len(rows),
        "numbers": [
            {"phone_number": r.phone_number, "most_common_scam": r.most_common_scam}
            for r in rows
        ],
        "synced_at": datetime.utcnow().isoformat(),
    }


@router.get("/{phone}/check")
async def check_number(
    phone: str,
    db: Session = Depends(get_db),
    _user=Depends(get_optional_user),
):
    """Check the reputation of a phone number. No login required."""
    try:
        phone = _normalize_phone(phone)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    cache_key = f"{_REPUTATION_CACHE_PREFIX}{phone}"
    cached = cache.cache_get(cache_key)
    if cached:
        return cached

    rep = db.query(NumberReputation).filter(NumberReputation.phone_number == phone).first()
    payload = _reputation_payload(phone, rep)
    cache.cache_set(cache_key, payload)
    return payload


@router.post("/report", status_code=201)
@limiter.limit("5/minute")
async def report_number(
    request: Request,
    payload: ReportRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    """Report a scam number. Login required."""
    # Duplicate guard: same user cannot report the same number more than once per 24 h
    since = datetime.utcnow() - timedelta(hours=24)
    duplicate = (
        db.query(ScamReport)
        .filter(
            ScamReport.reporter_id == user["sub"],
            ScamReport.reported_phone == payload.reported_phone,
            ScamReport.created_at >= since,
        )
        .first()
    )
    if duplicate:
        raise HTTPException(
            status_code=429,
            detail="You already reported this number in the last 24 hours. Thank you for staying vigilant.",
        )

    reporter_trust = _get_reporter_trust(db, user["sub"])

    # Velocity / coordinated-abuse detection: flag suspicious burst of reports
    velocity_flag = _detect_velocity_abuse(db, payload.reported_phone, user["sub"])

    report = ScamReport(
        reporter_id=user["sub"],
        reported_phone=payload.reported_phone,
        scam_type=payload.scam_type,
        description=payload.description,
        sms_content=payload.sms_content,
        amount_lost=payload.amount_lost,
        status=ReportStatus.pending,
    )
    db.add(report)

    reporter = db.query(User).filter(User.id == user["sub"]).first()
    if reporter:
        reporter.reports_count += 1

    now = datetime.utcnow()
    rep = db.query(NumberReputation).filter(
        NumberReputation.phone_number == payload.reported_phone
    ).first()

    if rep:
        rep.report_count += 1
        rep.last_reported_at = now
        rep.total_amount_stolen += payload.amount_lost or 0.0

        # Auto-verify only when NOT a velocity-abuse spike AND reporter has enough trust
        if (
            not velocity_flag
            and rep.report_count >= 3
            and reporter_trust >= settings.TRUST_SCORE_MIN_FOR_AUTO_VERIFY
        ):
            rep.verified_scammer = True
    else:
        rep = NumberReputation(
            phone_number=payload.reported_phone,
            report_count=1,
            total_amount_stolen=payload.amount_lost or 0.0,
            first_reported_at=now,
            last_reported_at=now,
        )
        db.add(rep)

    db.flush()
    rep.most_common_scam = _recalc_most_common(db, payload.reported_phone)
    db.commit()

    # Invalidate cache
    cache.cache_delete(f"{_REPUTATION_CACHE_PREFIX}{payload.reported_phone}")

    # Background tasks: watchlist notifications + proactive spike alert
    background_tasks.add_task(
        notifications.notify_watchlist,
        payload.reported_phone,
        "New Scam Report",
        f"A number on your watchlist has been reported for {payload.scam_type.value.replace('_', ' ')}.",
    )
    background_tasks.add_task(check_and_alert, payload.reported_phone)

    return {
        "message": "Report submitted. Thank you for protecting the community.",
        "velocity_flagged": velocity_flag,
    }


@router.post("/{phone}/upvote", status_code=200)
@limiter.limit("10/minute")
async def upvote_report(
    request: Request,
    phone: str,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    """Confirm you've encountered the same scammer. Upvotes the most recent pending/verified report."""
    try:
        phone = _normalize_phone(phone)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    rep = db.query(NumberReputation).filter(NumberReputation.phone_number == phone).first()
    if not rep:
        raise HTTPException(status_code=404, detail="No reports for this number")

    latest_report = (
        db.query(ScamReport)
        .filter(
            ScamReport.reported_phone == phone,
            ScamReport.status != ReportStatus.rejected,
        )
        .order_by(ScamReport.created_at.desc())
        .first()
    )
    if latest_report:
        latest_report.upvotes += 1
        db.commit()
        return {"message": "Confirmed. Thank you for protecting the community.", "upvotes": latest_report.upvotes}

    return {"message": "No active report found to upvote.", "upvotes": 0}


# ---------------------------------------------------------------------------
# Routes — my reports
# ---------------------------------------------------------------------------

@router.get("/my-reports")
async def my_reports(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    """List all reports submitted by the authenticated user."""
    reports = (
        db.query(ScamReport)
        .filter(ScamReport.reporter_id == user["sub"])
        .order_by(ScamReport.created_at.desc())
        .offset(skip)
        .limit(min(limit, 100))
        .all()
    )
    return [
        {
            "id": r.id,
            "reported_phone": r.reported_phone,
            "scam_type": r.scam_type,
            "description": r.description,
            "amount_lost": r.amount_lost,
            "status": r.status,
            "upvotes": r.upvotes,
            "created_at": r.created_at,
        }
        for r in reports
    ]


# ---------------------------------------------------------------------------
# Routes — watchlist
# ---------------------------------------------------------------------------

@router.post("/{phone}/watch", status_code=201)
async def watch_number(
    phone: str,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    """Add a number to your watchlist to receive push notifications about new reports."""
    try:
        phone = _normalize_phone(phone)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    existing = (
        db.query(Watchlist)
        .filter(Watchlist.user_id == user["sub"], Watchlist.phone_number == phone)
        .first()
    )
    if existing:
        raise HTTPException(status_code=409, detail="Already watching this number")

    db.add(Watchlist(user_id=user["sub"], phone_number=phone))
    db.commit()
    return {"message": f"Now watching {phone}. You'll be notified of new reports."}


@router.delete("/{phone}/watch", status_code=200)
async def unwatch_number(
    phone: str,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        phone = _normalize_phone(phone)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    entry = (
        db.query(Watchlist)
        .filter(Watchlist.user_id == user["sub"], Watchlist.phone_number == phone)
        .first()
    )
    if not entry:
        raise HTTPException(status_code=404, detail="Not watching this number")

    db.delete(entry)
    db.commit()
    return {"message": f"Removed {phone} from your watchlist."}


@router.get("/watchlist")
async def get_watchlist(
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    """Get all numbers on the authenticated user's watchlist with their current reputation."""
    entries = (
        db.query(Watchlist)
        .filter(Watchlist.user_id == user["sub"])
        .order_by(Watchlist.created_at.desc())
        .all()
    )
    result = []
    for entry in entries:
        rep = db.query(NumberReputation).filter(
            NumberReputation.phone_number == entry.phone_number
        ).first()
        result.append({
            "phone_number": entry.phone_number,
            "watched_since": entry.created_at,
            "reputation": _reputation_payload(entry.phone_number, rep),
        })
    return result


# ---------------------------------------------------------------------------
# Routes — escalation to authorities
# ---------------------------------------------------------------------------

@router.post("/escalate", status_code=201)
@limiter.limit("3/minute")
async def escalate_to_authority(
    request: Request,
    payload: EscalationRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    """
    Formally escalate a scam report to an authority or telecom operator.
    Supported targets: RNP (Rwanda National Police), MTN, Airtel, RURA.

    Note: Integration with these bodies' APIs requires bilateral agreements.
    Currently stores the escalation for admin follow-up and sends a
    confirmation to the user.
    """
    escalation = EscalationReport(
        reporter_id=user["sub"],
        scam_report_id=payload.scam_report_id,
        phone_number=payload.phone_number,
        escalated_to=payload.escalated_to,
        description=payload.description,
        amount_lost=payload.amount_lost,
        status="submitted",
    )
    db.add(escalation)
    db.commit()

    return {
        "message": (
            f"Escalation submitted to {payload.escalated_to}. "
            "Our team will forward this to the relevant authority within 24 hours."
        ),
        "escalation_id": escalation.id,
    }


@router.get("/my-escalations")
async def my_escalations(
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    rows = (
        db.query(EscalationReport)
        .filter(EscalationReport.reporter_id == user["sub"])
        .order_by(EscalationReport.created_at.desc())
        .all()
    )
    return [
        {
            "id": r.id,
            "phone_number": r.phone_number,
            "escalated_to": r.escalated_to,
            "status": r.status,
            "created_at": r.created_at,
        }
        for r in rows
    ]
