import csv
import io
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Header, Query, BackgroundTasks
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional

from db.database import get_db
from models.app import ScamReport, NumberReputation, ReportStatus, User, SmsFeedback, EscalationReport
from core.config import settings
from core.security import require_admin, hash_password
from services import cache, notifications

router = APIRouter(prefix="/admin", tags=["Admin"])

_REPUTATION_CACHE_PREFIX = "reputation:"


# ---------------------------------------------------------------------------
# Bootstrap — one-time admin promotion using the static ADMIN_API_KEY
# ---------------------------------------------------------------------------

@router.post("/bootstrap", status_code=200)
async def bootstrap_admin(
    phone_number: str,
    x_admin_key: str = Header(...),
    db: Session = Depends(get_db),
):
    """
    Promote an existing user to admin.
    Requires the static ADMIN_API_KEY header. Use once during initial setup.
    """
    if x_admin_key != settings.ADMIN_API_KEY:
        raise HTTPException(status_code=403, detail="Invalid admin key")

    user = db.query(User).filter(User.phone_number == phone_number).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_admin = True
    db.commit()
    return {"message": f"{phone_number} is now an admin. Log in again to get an admin JWT."}


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

@router.get("/dashboard")
async def dashboard(
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    """Single-call stats for the admin dashboard."""
    today = datetime.utcnow().date()
    week_ago = datetime.utcnow() - timedelta(days=7)

    total_users = db.query(func.count(User.id)).scalar() or 0
    total_reports = db.query(func.count(ScamReport.id)).scalar() or 0
    reports_today = (
        db.query(func.count(ScamReport.id))
        .filter(func.date(ScamReport.created_at) == today)
        .scalar() or 0
    )
    pending_reports = (
        db.query(func.count(ScamReport.id))
        .filter(ScamReport.status == ReportStatus.pending)
        .scalar() or 0
    )
    verified_scammers = (
        db.query(func.count(NumberReputation.phone_number))
        .filter(NumberReputation.verified_scammer == True)
        .scalar() or 0
    )
    new_verified_this_week = (
        db.query(func.count(NumberReputation.phone_number))
        .filter(
            NumberReputation.verified_scammer == True,
            NumberReputation.last_reported_at >= week_ago,
        )
        .scalar() or 0
    )
    total_stolen = db.query(func.sum(NumberReputation.total_amount_stolen)).scalar() or 0.0

    # SMS feedback accuracy
    total_feedback = db.query(func.count(SmsFeedback.id)).scalar() or 0
    correct_feedback = (
        db.query(func.count(SmsFeedback.id))
        .filter(SmsFeedback.user_says_correct == True)
        .scalar() or 0
    )
    sms_accuracy = round(correct_feedback / total_feedback * 100, 1) if total_feedback > 0 else None

    top_scam_types = (
        db.query(ScamReport.scam_type, func.count(ScamReport.id).label("count"))
        .group_by(ScamReport.scam_type)
        .order_by(func.count(ScamReport.id).desc())
        .limit(5)
        .all()
    )

    pending_escalations = (
        db.query(func.count(EscalationReport.id))
        .filter(EscalationReport.status == "submitted")
        .scalar() or 0
    )

    return {
        "total_users": total_users,
        "total_reports": total_reports,
        "reports_today": reports_today,
        "pending_reports": pending_reports,
        "verified_scammers": verified_scammers,
        "new_verified_this_week": new_verified_this_week,
        "total_amount_stolen_rwf": round(total_stolen, 2),
        "sms_analysis_accuracy_pct": sms_accuracy,
        "pending_escalations": pending_escalations,
        "top_scam_types": [{"type": s.scam_type, "count": s.count} for s in top_scam_types],
    }


# ---------------------------------------------------------------------------
# Reports CRUD
# ---------------------------------------------------------------------------

@router.get("/reports")
async def list_reports(
    status: Optional[ReportStatus] = None,
    skip: int = 0,
    limit: int = Query(default=50, le=200),
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    q = db.query(ScamReport)
    if status:
        q = q.filter(ScamReport.status == status)
    reports = q.order_by(ScamReport.created_at.desc()).offset(skip).limit(limit).all()

    return [
        {
            "id": r.id,
            "reporter_id": r.reporter_id,
            "reported_phone": r.reported_phone,
            "scam_type": r.scam_type,
            "description": r.description,
            "sms_content": r.sms_content,
            "amount_lost": r.amount_lost,
            "status": r.status,
            "upvotes": r.upvotes,
            "created_at": r.created_at,
        }
        for r in reports
    ]


@router.post("/reports/{report_id}/verify")
async def verify_report(
    report_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    report = db.query(ScamReport).filter(ScamReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    if report.status == ReportStatus.verified:
        return {"message": "Report already verified"}

    report.status = ReportStatus.verified

    rep = db.query(NumberReputation).filter(
        NumberReputation.phone_number == report.reported_phone
    ).first()
    if rep:
        rep.verified_scammer = True

    # Boost reporter trust score
    if report.reporter_id:
        reporter = db.query(User).filter(User.id == report.reporter_id).first()
        if reporter:
            reporter.trust_score = min(
                settings.TRUST_SCORE_MAX,
                (reporter.trust_score or 1.0) + settings.TRUST_SCORE_VERIFIED_BONUS,
            )

    db.commit()

    cache.cache_delete(f"{_REPUTATION_CACHE_PREFIX}{report.reported_phone}")
    background_tasks.add_task(
        notifications.notify_watchlist,
        report.reported_phone,
        "⚠️ Confirmed Scammer",
        "A number on your watchlist has been officially verified as a scammer.",
    )

    return {"message": "Report verified. Number flagged as confirmed scammer."}


@router.post("/reports/{report_id}/reject")
async def reject_report(
    report_id: str,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    report = db.query(ScamReport).filter(ScamReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    if report.status == ReportStatus.rejected:
        return {"message": "Report already rejected"}

    report.status = ReportStatus.rejected

    rep = db.query(NumberReputation).filter(
        NumberReputation.phone_number == report.reported_phone
    ).first()
    if rep and rep.report_count > 0:
        rep.report_count -= 1
        rep.total_amount_stolen = max(0.0, rep.total_amount_stolen - (report.amount_lost or 0.0))
        if rep.report_count < 3:
            rep.verified_scammer = False
        top = (
            db.query(ScamReport.scam_type, func.count(ScamReport.id).label("cnt"))
            .filter(
                ScamReport.reported_phone == report.reported_phone,
                ScamReport.status != ReportStatus.rejected,
            )
            .group_by(ScamReport.scam_type)
            .order_by(func.count(ScamReport.id).desc())
            .first()
        )
        rep.most_common_scam = top.scam_type if top else None

    # Penalise reporter trust score
    if report.reporter_id:
        reporter = db.query(User).filter(User.id == report.reporter_id).first()
        if reporter:
            reporter.trust_score = max(
                settings.TRUST_SCORE_MIN,
                (reporter.trust_score or 1.0) - settings.TRUST_SCORE_REJECTED_PENALTY,
            )

    db.commit()
    cache.cache_delete(f"{_REPUTATION_CACHE_PREFIX}{report.reported_phone}")
    return {"message": "Report rejected and reputation adjusted."}


# ---------------------------------------------------------------------------
# Number management
# ---------------------------------------------------------------------------

@router.get("/numbers")
async def list_flagged_numbers(
    verified_only: bool = False,
    skip: int = 0,
    limit: int = Query(default=50, le=200),
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    q = db.query(NumberReputation)
    if verified_only:
        q = q.filter(NumberReputation.verified_scammer == True)
    numbers = q.order_by(NumberReputation.report_count.desc()).offset(skip).limit(limit).all()

    return [
        {
            "phone_number": n.phone_number,
            "report_count": n.report_count,
            "verified_scammer": n.verified_scammer,
            "most_common_scam": n.most_common_scam,
            "total_amount_stolen": n.total_amount_stolen,
            "first_reported_at": n.first_reported_at,
            "last_reported_at": n.last_reported_at,
        }
        for n in numbers
    ]


@router.get("/numbers/{phone}/network")
async def scammer_network(
    phone: str,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    """
    Scammer network analysis: find other numbers reported by the same users
    who reported this number. Surfaces fraud rings operating multiple numbers.
    """
    # Step 1: find all users who reported this number
    reporter_ids = (
        db.query(ScamReport.reporter_id)
        .filter(
            ScamReport.reported_phone == phone,
            ScamReport.reporter_id.isnot(None),
        )
        .distinct()
        .all()
    )
    reporter_id_list = [r.reporter_id for r in reporter_ids]

    if not reporter_id_list:
        return {"phone_number": phone, "related_numbers": [], "shared_reporters": 0}

    # Step 2: find other numbers those users also reported
    related = (
        db.query(
            ScamReport.reported_phone,
            func.count(ScamReport.reporter_id.distinct()).label("shared_reporters"),
        )
        .filter(
            ScamReport.reporter_id.in_(reporter_id_list),
            ScamReport.reported_phone != phone,
        )
        .group_by(ScamReport.reported_phone)
        .order_by(func.count(ScamReport.reporter_id.distinct()).desc())
        .limit(20)
        .all()
    )

    result = []
    for row in related:
        rep = db.query(NumberReputation).filter(
            NumberReputation.phone_number == row.reported_phone
        ).first()
        result.append({
            "phone_number": row.reported_phone,
            "shared_reporters": row.shared_reporters,
            "verified_scammer": rep.verified_scammer if rep else False,
            "report_count": rep.report_count if rep else 0,
        })

    return {
        "phone_number": phone,
        "total_reporters": len(reporter_id_list),
        "related_numbers": result,
    }


@router.post("/numbers/{phone}/flag")
async def manually_flag_number(
    phone: str,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    rep = db.query(NumberReputation).filter(NumberReputation.phone_number == phone).first()
    if not rep:
        raise HTTPException(status_code=404, detail="No reputation record for this number")
    rep.verified_scammer = True
    db.commit()
    cache.cache_delete(f"{_REPUTATION_CACHE_PREFIX}{phone}")
    return {"message": f"{phone} has been manually flagged as a verified scammer."}


@router.delete("/numbers/{phone}/unflag")
async def unflag_number(
    phone: str,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    rep = db.query(NumberReputation).filter(NumberReputation.phone_number == phone).first()
    if not rep:
        raise HTTPException(status_code=404, detail="No reputation record for this number")
    rep.verified_scammer = False
    db.commit()
    cache.cache_delete(f"{_REPUTATION_CACHE_PREFIX}{phone}")
    return {"message": f"Verified scammer flag removed from {phone}."}


# ---------------------------------------------------------------------------
# Escalations
# ---------------------------------------------------------------------------

@router.get("/escalations")
async def list_escalations(
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = Query(default=50, le=200),
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    q = db.query(EscalationReport)
    if status:
        q = q.filter(EscalationReport.status == status)
    rows = q.order_by(EscalationReport.created_at.desc()).offset(skip).limit(limit).all()
    return [
        {
            "id": r.id,
            "phone_number": r.phone_number,
            "escalated_to": r.escalated_to,
            "description": r.description,
            "amount_lost": r.amount_lost,
            "status": r.status,
            "created_at": r.created_at,
        }
        for r in rows
    ]


@router.patch("/escalations/{escalation_id}/status")
async def update_escalation_status(
    escalation_id: str,
    new_status: str,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    allowed = {"submitted", "acknowledged", "resolved"}
    if new_status not in allowed:
        raise HTTPException(status_code=422, detail=f"status must be one of: {', '.join(allowed)}")
    esc = db.query(EscalationReport).filter(EscalationReport.id == escalation_id).first()
    if not esc:
        raise HTTPException(status_code=404, detail="Escalation not found")
    esc.status = new_status
    db.commit()
    return {"message": f"Status updated to {new_status}."}


# ---------------------------------------------------------------------------
# SMS feedback review
# ---------------------------------------------------------------------------

@router.get("/sms-feedback")
async def list_sms_feedback(
    correct_only: Optional[bool] = None,
    skip: int = 0,
    limit: int = Query(default=50, le=200),
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    """Review SMS analysis feedback to identify patterns that need fixing."""
    q = db.query(SmsFeedback)
    if correct_only is not None:
        q = q.filter(SmsFeedback.user_says_correct == correct_only)
    rows = q.order_by(SmsFeedback.created_at.desc()).offset(skip).limit(limit).all()
    return [
        {
            "id": r.id,
            "sender": r.sender,
            "message_snippet": r.message_snippet,
            "verdict_given": r.verdict_given,
            "user_says_correct": r.user_says_correct,
            "analysis_source": r.analysis_source,
            "created_at": r.created_at,
        }
        for r in rows
    ]


# ---------------------------------------------------------------------------
# Users
# ---------------------------------------------------------------------------

@router.get("/users")
async def list_users(
    skip: int = 0,
    limit: int = Query(default=50, le=200),
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    users = db.query(User).order_by(User.created_at.desc()).offset(skip).limit(limit).all()
    return [
        {
            "id": u.id,
            "phone_number": u.phone_number,
            "name": u.name,
            "is_active": u.is_active,
            "is_admin": u.is_admin,
            "reports_count": u.reports_count,
            "trust_score": round(u.trust_score or 1.0, 2),
            "created_at": u.created_at,
        }
        for u in users
    ]


# ---------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------

@router.get("/export/reports")
async def export_reports(
    status: Optional[ReportStatus] = None,
    db: Session = Depends(get_db),
    _admin=Depends(require_admin),
):
    """Download all reports as a CSV file — for law enforcement submission."""
    q = db.query(ScamReport)
    if status:
        q = q.filter(ScamReport.status == status)
    reports = q.order_by(ScamReport.created_at.desc()).all()

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=[
        "id", "reported_phone", "scam_type", "description",
        "sms_content", "amount_lost", "status", "upvotes", "created_at",
    ])
    writer.writeheader()
    for r in reports:
        writer.writerow({
            "id": r.id,
            "reported_phone": r.reported_phone,
            "scam_type": r.scam_type,
            "description": r.description or "",
            "sms_content": r.sms_content or "",
            "amount_lost": r.amount_lost or "",
            "status": r.status,
            "upvotes": r.upvotes,
            "created_at": r.created_at,
        })

    filename = f"fraudguard_reports_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
