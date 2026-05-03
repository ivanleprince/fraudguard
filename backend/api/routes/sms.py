from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field
from typing import Optional
from slowapi import Limiter
from slowapi.util import get_remote_address
from services.sms_analyzer import analyze_sms
from core.security import get_optional_user
from db.database import get_db
from sqlalchemy.orm import Session

router = APIRouter(prefix="/sms", tags=["SMS"])
limiter = Limiter(key_func=get_remote_address)


class SMSCheckRequest(BaseModel):
    sender: str = Field(..., max_length=100)
    message: str = Field(..., max_length=2000)


class SmsFeedbackRequest(BaseModel):
    sender: str = Field(..., max_length=100)
    message: str = Field(..., max_length=2000)
    verdict_given: str = Field(..., pattern="^(safe|suspicious|fake)$")
    user_says_correct: bool
    analysis_source: Optional[str] = None


@router.post("/check")
@limiter.limit("30/minute")
async def check_sms(request: Request, payload: SMSCheckRequest, _user=Depends(get_optional_user)):
    """
    Analyze an SMS to determine if it's real or fake.
    Works without login — called automatically in background on Android.
    """
    result = analyze_sms(sender=payload.sender, message=payload.message)
    return result


@router.post("/feedback", status_code=201)
@limiter.limit("20/minute")
async def submit_feedback(
    request: Request,
    payload: SmsFeedbackRequest,
    db: Session = Depends(get_db),
    _user=Depends(get_optional_user),
):
    """
    Submit feedback on whether an SMS verdict was correct.
    Used to identify where regex/Claude analysis is wrong and improve patterns over time.
    Accessible without login so background SMS scans can also submit feedback.
    """
    from models.app import SmsFeedback

    feedback = SmsFeedback(
        sender=payload.sender,
        message_snippet=payload.message[:200],
        verdict_given=payload.verdict_given,
        user_says_correct=payload.user_says_correct,
        analysis_source=payload.analysis_source,
    )
    db.add(feedback)
    db.commit()
    return {"message": "Feedback recorded. Thank you for helping us improve."}
