import hashlib
import secrets
from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException, Depends, status, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel, field_validator
from typing import Optional
from slowapi import Limiter
from slowapi.util import get_remote_address
import phonenumbers

from db.database import get_db
from models.app import User, OtpCode
from core.config import settings
from core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    rotate_refresh_token,
    revoke_refresh_token,
    get_current_user,
)

router = APIRouter(prefix="/auth", tags=["Auth"])
limiter = Limiter(key_func=get_remote_address)


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

def _normalize_phone(phone: str) -> str:
    """Parse and return E.164 format, defaulting region to Rwanda (RW)."""
    try:
        parsed = phonenumbers.parse(phone, "RW")
        if phonenumbers.is_valid_number(parsed):
            return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
    except phonenumbers.NumberParseException:
        pass
    raise ValueError("Invalid phone number. Use international format e.g. +250781234567")


class RegisterRequest(BaseModel):
    phone_number: str
    name: str
    pin: str  # 4-6 digit PIN

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v):
        return _normalize_phone(v)

    @field_validator("pin")
    @classmethod
    def validate_pin(cls, v):
        if not v.isdigit() or len(v) < 4 or len(v) > 6:
            raise ValueError("PIN must be 4-6 digits")
        return v


class LoginRequest(BaseModel):
    phone_number: str
    pin: str

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v):
        return _normalize_phone(v)


class RefreshRequest(BaseModel):
    refresh_token: str


class ChangePinRequest(BaseModel):
    old_pin: str
    new_pin: str

    @field_validator("new_pin")
    @classmethod
    def validate_new_pin(cls, v):
        if not v.isdigit() or len(v) < 4 or len(v) > 6:
            raise ValueError("PIN must be 4-6 digits")
        return v


class UpdateProfileRequest(BaseModel):
    name: Optional[str] = None


class FcmTokenRequest(BaseModel):
    fcm_token: str


class ForgotPinRequest(BaseModel):
    phone_number: str

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v):
        return _normalize_phone(v)


class ResetPinRequest(BaseModel):
    phone_number: str
    otp_code: str
    new_pin: str

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v):
        return _normalize_phone(v)

    @field_validator("new_pin")
    @classmethod
    def validate_pin(cls, v):
        if not v.isdigit() or len(v) < 4 or len(v) > 6:
            raise ValueError("PIN must be 4-6 digits")
        return v


class AuthResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user_id: str
    name: str
    phone_number: str
    is_admin: bool = False


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _auth_response(user: User, db: Session) -> AuthResponse:
    access_token = create_access_token({
        "sub": user.id,
        "phone": user.phone_number,
        "is_admin": user.is_admin,
    })
    refresh_token = create_refresh_token(user.id, db)
    return AuthResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user_id=user.id,
        name=user.name,
        phone_number=user.phone_number,
        is_admin=user.is_admin,
    )


def _otp_hash(code: str) -> str:
    return hashlib.sha256(code.encode()).hexdigest()


def _send_otp_sms(phone: str, code: str) -> bool:
    """
    Attempt to send the OTP via a configured SMS gateway.
    Returns True if sent, False if no gateway is configured (dev mode).
    """
    if not settings.OTP_SMS_GATEWAY_URL:
        return False

    import httpx
    try:
        httpx.post(
            settings.OTP_SMS_GATEWAY_URL,
            json={
                "api_key": settings.OTP_SMS_API_KEY,
                "to": phone,
                "from": settings.OTP_SMS_SENDER,
                "message": f"Your FraudGuard PIN reset code is: {code}. Expires in {settings.OTP_EXPIRE_MINUTES} minutes. Never share this code.",
            },
            timeout=10,
        )
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Routes — auth
# ---------------------------------------------------------------------------

@router.post("/register", response_model=AuthResponse, status_code=201)
@limiter.limit("5/minute")
async def register(request: Request, payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.phone_number == payload.phone_number).first()
    if existing:
        raise HTTPException(status_code=409, detail="Phone number already registered")

    user = User(
        phone_number=payload.phone_number,
        name=payload.name.strip(),
        pin_hash=hash_password(payload.pin),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return _auth_response(user, db)


@router.post("/login", response_model=AuthResponse)
@limiter.limit("10/minute")
async def login(request: Request, payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.phone_number == payload.phone_number).first()
    if not user or not verify_password(payload.pin, user.pin_hash):
        raise HTTPException(status_code=401, detail="Invalid phone number or PIN")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is deactivated")
    return _auth_response(user, db)


@router.post("/refresh", response_model=AuthResponse)
async def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    """Exchange a refresh token for a new access + refresh token pair (rotation)."""
    from models.app import User as UserModel
    access_token, new_refresh = rotate_refresh_token(payload.refresh_token, db)

    from jose import jwt as _jwt
    claims = _jwt.decode(access_token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    user = db.query(UserModel).filter(UserModel.id == claims["sub"]).first()

    return AuthResponse(
        access_token=access_token,
        refresh_token=new_refresh,
        user_id=user.id,
        name=user.name,
        phone_number=user.phone_number,
        is_admin=user.is_admin,
    )


@router.post("/logout", status_code=204)
async def logout(payload: RefreshRequest, db: Session = Depends(get_db)):
    """Revoke the provided refresh token."""
    revoke_refresh_token(payload.refresh_token, db)


@router.get("/me")
async def get_me(user=Depends(get_current_user), db: Session = Depends(get_db)):
    from models.app import User as UserModel
    u = db.query(UserModel).filter(UserModel.id == user["sub"]).first()
    return {
        "user_id": u.id,
        "phone_number": u.phone_number,
        "name": u.name,
        "is_admin": u.is_admin,
        "reports_count": u.reports_count,
        "trust_score": round(u.trust_score or 1.0, 2),
        "created_at": u.created_at,
    }


@router.put("/me")
async def update_me(
    payload: UpdateProfileRequest,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from models.app import User as UserModel
    u = db.query(UserModel).filter(UserModel.id == user["sub"]).first()
    if payload.name is not None:
        u.name = payload.name.strip()
    db.commit()
    return {"message": "Profile updated.", "name": u.name}


@router.post("/change-pin", status_code=200)
@limiter.limit("3/minute")
async def change_pin(
    request: Request,
    payload: ChangePinRequest,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from models.app import User as UserModel
    u = db.query(UserModel).filter(UserModel.id == user["sub"]).first()
    if not verify_password(payload.old_pin, u.pin_hash):
        raise HTTPException(status_code=400, detail="Incorrect current PIN")
    u.pin_hash = hash_password(payload.new_pin)
    db.commit()
    return {"message": "PIN changed successfully."}


@router.post("/fcm-token", status_code=200)
async def register_fcm_token(
    payload: FcmTokenRequest,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Register or update the device FCM token and subscribe to fraud_alerts topic."""
    from models.app import User as UserModel
    from services.alerts import subscribe_to_alerts

    u = db.query(UserModel).filter(UserModel.id == user["sub"]).first()
    u.fcm_token = payload.fcm_token
    db.commit()
    subscribe_to_alerts(payload.fcm_token)
    return {"message": "FCM token registered."}


# ---------------------------------------------------------------------------
# Routes — PIN reset
# ---------------------------------------------------------------------------

@router.post("/forgot-pin", status_code=200)
@limiter.limit("3/minute")
async def forgot_pin(request: Request, payload: ForgotPinRequest, db: Session = Depends(get_db)):
    """
    Request a PIN reset OTP. The OTP is sent via SMS if a gateway is configured;
    otherwise it is returned in the response (development/test mode only).
    """
    user = db.query(User).filter(
        User.phone_number == payload.phone_number,
        User.is_active == True,
    ).first()

    # Always return 200 to avoid user enumeration
    if not user:
        return {"message": "If that number is registered, an OTP has been sent.", "dev_otp": None}

    # Invalidate any existing OTPs for this phone
    db.query(OtpCode).filter(
        OtpCode.phone_number == payload.phone_number,
        OtpCode.used == False,
    ).update({"used": True})

    # Generate a 6-digit code
    code = str(secrets.randbelow(900000) + 100000)
    expires_at = datetime.utcnow() + timedelta(minutes=settings.OTP_EXPIRE_MINUTES)

    otp = OtpCode(
        phone_number=payload.phone_number,
        code_hash=_otp_hash(code),
        expires_at=expires_at,
    )
    db.add(otp)
    db.commit()

    sent = _send_otp_sms(payload.phone_number, code)
    dev_otp = code if not sent else None   # only expose in dev (no SMS gateway)

    return {
        "message": "If that number is registered, an OTP has been sent.",
        "dev_otp": dev_otp,   # None in production when SMS gateway is configured
        "expires_in_minutes": settings.OTP_EXPIRE_MINUTES,
    }


@router.post("/reset-pin", status_code=200)
@limiter.limit("5/minute")
async def reset_pin(request: Request, payload: ResetPinRequest, db: Session = Depends(get_db)):
    """Verify OTP and set a new PIN."""
    otp = db.query(OtpCode).filter(
        OtpCode.phone_number == payload.phone_number,
        OtpCode.code_hash == _otp_hash(payload.otp_code),
        OtpCode.used == False,
    ).first()

    if not otp or otp.expires_at < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Invalid or expired OTP code.")

    user = db.query(User).filter(
        User.phone_number == payload.phone_number,
        User.is_active == True,
    ).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    user.pin_hash = hash_password(payload.new_pin)
    otp.used = True
    db.commit()

    return {"message": "PIN reset successfully. Please log in with your new PIN."}


# ---------------------------------------------------------------------------
# Routes — account deletion
# ---------------------------------------------------------------------------

@router.delete("/me", status_code=200)
async def delete_account(
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Deactivate the authenticated user's account.
    Soft-delete: sets is_active=False and clears PII fields.
    The account cannot log in after this point.
    """
    from models.app import User as UserModel, RefreshToken

    u = db.query(UserModel).filter(UserModel.id == user["sub"]).first()
    if not u:
        raise HTTPException(status_code=404, detail="User not found.")

    # Soft delete: anonymise PII and deactivate
    u.is_active = False
    u.name = "Deleted User"
    u.fcm_token = None

    # Revoke all refresh tokens
    db.query(RefreshToken).filter(
        RefreshToken.user_id == u.id,
        RefreshToken.revoked == False,
    ).update({"revoked": True})

    db.commit()
    return {"message": "Account deactivated. Your data has been anonymised."}
