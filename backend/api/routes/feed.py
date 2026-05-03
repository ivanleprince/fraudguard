from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, cast, Date
from datetime import datetime, timedelta
from db.database import get_db
from models.app import ScamReport, NumberReputation, ScamType, ReportStatus
from core.security import get_optional_user

router = APIRouter(prefix="/feed", tags=["Feed"])


@router.get("/")
async def get_feed(
    skip: int = 0,
    limit: int = Query(default=20, le=50),
    scam_type: ScamType = None,
    db: Session = Depends(get_db),
    _user=Depends(get_optional_user),
):
    """Community feed of recent scam reports."""
    q = db.query(ScamReport).filter(ScamReport.status != ReportStatus.rejected)
    if scam_type:
        q = q.filter(ScamReport.scam_type == scam_type)
    reports = q.order_by(ScamReport.created_at.desc()).offset(skip).limit(limit).all()

    return [
        {
            "id": r.id,
            "reported_phone": _mask(r.reported_phone),
            "scam_type": r.scam_type,
            "description": r.description,
            "amount_lost": r.amount_lost,
            "upvotes": r.upvotes,
            "created_at": r.created_at,
        }
        for r in reports
    ]


@router.get("/stats")
async def get_stats(db: Session = Depends(get_db), _user=Depends(get_optional_user)):
    """App-wide stats for the home screen."""
    total_reports = db.query(func.count(ScamReport.id)).scalar() or 0
    verified_scammers = (
        db.query(func.count(NumberReputation.phone_number))
        .filter(NumberReputation.verified_scammer == True)
        .scalar() or 0
    )
    total_stolen = db.query(func.sum(NumberReputation.total_amount_stolen)).scalar() or 0.0
    scam_types = (
        db.query(ScamReport.scam_type, func.count(ScamReport.id).label("count"))
        .group_by(ScamReport.scam_type)
        .order_by(func.count(ScamReport.id).desc())
        .limit(3)
        .all()
    )

    return {
        "total_reports": total_reports,
        "verified_scammers": verified_scammers,
        "total_amount_stolen_rwf": round(total_stolen, 2),
        "top_scam_types": [{"type": s.scam_type, "count": s.count} for s in scam_types],
    }


@router.get("/trending")
async def get_trending(
    days: int = Query(default=7, ge=1, le=30),
    limit: int = Query(default=10, le=50),
    db: Session = Depends(get_db),
    _user=Depends(get_optional_user),
):
    """Numbers with the most new reports in the last N days."""
    since = datetime.utcnow() - timedelta(days=days)
    rows = (
        db.query(
            ScamReport.reported_phone,
            func.count(ScamReport.id).label("recent_reports"),
            func.max(ScamReport.scam_type).label("scam_type"),
        )
        .filter(ScamReport.created_at >= since)
        .group_by(ScamReport.reported_phone)
        .order_by(func.count(ScamReport.id).desc())
        .limit(limit)
        .all()
    )

    result = []
    for row in rows:
        rep = db.query(NumberReputation).filter(
            NumberReputation.phone_number == row.reported_phone
        ).first()
        result.append({
            "phone_number": _mask(row.reported_phone),
            "recent_reports": row.recent_reports,
            "scam_type": row.scam_type,
            "verified_scammer": rep.verified_scammer if rep else False,
            "total_reports": rep.report_count if rep else row.recent_reports,
        })
    return result


@router.get("/stats/trend")
async def get_trend(
    days: int = Query(default=30, ge=7, le=90),
    db: Session = Depends(get_db),
    _user=Depends(get_optional_user),
):
    """Daily report counts over the last N days — used for charts."""
    since = datetime.utcnow() - timedelta(days=days)

    rows = (
        db.query(
            cast(ScamReport.created_at, Date).label("day"),
            func.count(ScamReport.id).label("count"),
        )
        .filter(ScamReport.created_at >= since)
        .group_by(cast(ScamReport.created_at, Date))
        .order_by(cast(ScamReport.created_at, Date))
        .all()
    )

    # Fill in zero-count days so the frontend always gets a complete series
    data = {str(r.day): r.count for r in rows}
    series = []
    for i in range(days):
        day = (datetime.utcnow() - timedelta(days=days - 1 - i)).date()
        series.append({"date": str(day), "reports": data.get(str(day), 0)})

    return {"days": days, "series": series}


@router.get("/stats/by-type")
async def get_by_type(
    days: int = Query(default=30, ge=7, le=90),
    db: Session = Depends(get_db),
    _user=Depends(get_optional_user),
):
    """Report breakdown by scam type over the last N days."""
    since = datetime.utcnow() - timedelta(days=days)
    rows = (
        db.query(ScamReport.scam_type, func.count(ScamReport.id).label("count"))
        .filter(ScamReport.created_at >= since)
        .group_by(ScamReport.scam_type)
        .order_by(func.count(ScamReport.id).desc())
        .all()
    )
    return {"days": days, "breakdown": [{"scam_type": r.scam_type, "count": r.count} for r in rows]}


def _mask(phone: str) -> str:
    """Partially hide phone number for privacy: +250781***456"""
    if len(phone) < 7:
        return phone
    return phone[:-6] + "***" + phone[-3:]
