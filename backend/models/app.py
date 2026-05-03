from sqlalchemy import Column, String, Float, Boolean, DateTime, Integer, Text, Enum, UniqueConstraint, ForeignKey
from sqlalchemy.sql import func
from db.database import Base
import uuid
import enum


def new_id():
    return str(uuid.uuid4())


class ScamType(str, enum.Enum):
    fake_momo_credit = "fake_momo_credit"   # Fake "you received money" SMS
    refund_scam = "refund_scam"             # "I sent by mistake, send back"
    fake_agent = "fake_agent"               # Impersonating MTN/Airtel agent
    fake_prize = "fake_prize"               # Lottery / prize scam
    pin_request = "pin_request"             # Asking for PIN or OTP
    fake_error = "fake_error"               # "System error, verify your account"
    other = "other"


class ReportStatus(str, enum.Enum):
    pending = "pending"
    verified = "verified"
    rejected = "rejected"


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=new_id)
    phone_number = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(100))
    pin_hash = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    reports_count = Column(Integer, default=0)
    fcm_token = Column(String(500), nullable=True)   # Firebase device token for push notifications
    trust_score = Column(Float, default=1.0)          # Reporter credibility: 0.1–2.0, starts at 1.0
    created_at = Column(DateTime, server_default=func.now())


class RefreshToken(Base):
    """Long-lived refresh tokens stored server-side so they can be revoked."""
    __tablename__ = "refresh_tokens"

    id = Column(String(36), primary_key=True, default=new_id)
    user_id = Column(String(36), nullable=False, index=True)
    token_hash = Column(String(128), nullable=False, unique=True)  # SHA-256 of the raw token
    expires_at = Column(DateTime, nullable=False)
    revoked = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())


class ScamReport(Base):
    __tablename__ = "scam_reports"

    id = Column(String(36), primary_key=True, default=new_id)
    reporter_id = Column(String(36), nullable=True)       # null = anonymous
    reported_phone = Column(String(20), nullable=False, index=True)
    scam_type = Column(Enum(ScamType), nullable=False)
    description = Column(Text)
    sms_content = Column(Text)                            # The fake SMS they received
    amount_lost = Column(Float, nullable=True)            # RWF lost if any
    status = Column(Enum(ReportStatus), default=ReportStatus.pending)
    upvotes = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())


class NumberReputation(Base):
    """Aggregated reputation per phone number — updated on each report."""
    __tablename__ = "number_reputations"

    phone_number = Column(String(20), primary_key=True)
    report_count = Column(Integer, default=0)
    verified_scammer = Column(Boolean, default=False)
    most_common_scam = Column(Enum(ScamType), nullable=True)
    total_amount_stolen = Column(Float, default=0.0)
    last_reported_at = Column(DateTime, nullable=True)
    first_reported_at = Column(DateTime, nullable=True)


class Watchlist(Base):
    """Numbers a user wants to be notified about when new reports come in."""
    __tablename__ = "watchlist"

    id = Column(String(36), primary_key=True, default=new_id)
    user_id = Column(String(36), nullable=False, index=True)
    phone_number = Column(String(20), nullable=False, index=True)
    created_at = Column(DateTime, server_default=func.now())

    __table_args__ = (UniqueConstraint("user_id", "phone_number", name="uq_watchlist_user_phone"),)


class OtpCode(Base):
    """Short-lived OTP codes for PIN reset. Stored hashed."""
    __tablename__ = "otp_codes"

    id = Column(String(36), primary_key=True, default=new_id)
    phone_number = Column(String(20), nullable=False, index=True)
    code_hash = Column(String(128), nullable=False)   # SHA-256 of the 6-digit code
    expires_at = Column(DateTime, nullable=False)
    used = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())


class SmsFeedback(Base):
    """User feedback on whether an SMS verdict was correct — used to improve analysis."""
    __tablename__ = "sms_feedbacks"

    id = Column(String(36), primary_key=True, default=new_id)
    sender = Column(String(100), nullable=False)
    message_snippet = Column(String(200), nullable=False)  # first 200 chars
    verdict_given = Column(String(20), nullable=False)     # safe | suspicious | fake
    user_says_correct = Column(Boolean, nullable=False)    # True = verdict was right
    analysis_source = Column(String(30), nullable=True)    # regex | claude | regex+claude
    created_at = Column(DateTime, server_default=func.now())


class EscalationReport(Base):
    """Formal escalation of a scam report to authorities or telecoms."""
    __tablename__ = "escalation_reports"

    id = Column(String(36), primary_key=True, default=new_id)
    reporter_id = Column(String(36), nullable=True, index=True)
    scam_report_id = Column(String(36), nullable=True)          # optional link to ScamReport
    phone_number = Column(String(20), nullable=False, index=True)
    escalated_to = Column(String(50), nullable=False)           # RNP | MTN | Airtel | RURA
    description = Column(Text, nullable=True)
    amount_lost = Column(Float, nullable=True)
    status = Column(String(20), default="submitted")            # submitted | acknowledged | resolved
    created_at = Column(DateTime, server_default=func.now())
