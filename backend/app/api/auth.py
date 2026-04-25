import random
from datetime import datetime, timedelta

import phonenumbers
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import create_access_token, get_password_hash, verify_password
from app.db.session import get_db
from app.models.models import OTPCode, RoleEnum, User
from app.schemas.schemas import LoginRequest, OTPVerify, TokenResponse, UserSignup

router = APIRouter(prefix="/auth", tags=["auth"])


def _validate_phone(number: str) -> str:
    try:
        parsed = phonenumbers.parse(number, None)
        if not phonenumbers.is_valid_number(parsed):
            raise ValueError("invalid")
        return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Invalid phone number") from exc


@router.post("/signup")
def signup(payload: UserSignup, db: Session = Depends(get_db)):
    phone = _validate_phone(payload.phone_number)
    if db.query(User).filter(User.phone_number == phone).first():
        raise HTTPException(status_code=409, detail="Phone already registered")

    user = User(phone_number=phone, password_hash=get_password_hash(payload.password), role=RoleEnum.USER)
    db.add(user)
    db.commit()
    return {"message": "Account created. Verify OTP to continue."}


@router.post("/otp/send")
def send_otp(phone_number: str, db: Session = Depends(get_db)):
    phone = _validate_phone(phone_number)
    otp = f"{random.randint(100000, 999999)}"
    db.add(
        OTPCode(
            phone_number=phone,
            code=otp,
            expires_at=datetime.utcnow() + timedelta(minutes=settings.otp_expire_minutes),
        )
    )
    db.commit()
    # integrate with Twilio / SMS provider in production
    return {"message": "OTP generated", "otp_for_dev_only": otp}


@router.post("/otp/verify")
def verify_otp(payload: OTPVerify, db: Session = Depends(get_db)):
    phone = _validate_phone(payload.phone_number)
    rec = (
        db.query(OTPCode)
        .filter(OTPCode.phone_number == phone, OTPCode.code == payload.otp_code, OTPCode.used.is_(False))
        .order_by(OTPCode.id.desc())
        .first()
    )
    if not rec or rec.expires_at < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Invalid/expired OTP")

    user = db.query(User).filter(User.phone_number == phone).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    rec.used = True
    user.otp_verified = True
    db.commit()
    return {"message": "Phone verified. Await admin activation after payment."}


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    phone = _validate_phone(payload.phone_number)
    user = db.query(User).filter(User.phone_number == phone).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not user.otp_verified:
        raise HTTPException(status_code=403, detail="OTP verification required")
    token = create_access_token(str(user.id))
    return TokenResponse(access_token=token)
