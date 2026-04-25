from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class PaymentStatus(str, Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class MatchConfidence(str, Enum):
    exact_match = "exact_match"
    partial_match = "partial_match"
    not_found = "not_found"


class UserSignup(BaseModel):
    phone_number: str
    password: str = Field(min_length=8)


class OTPVerify(BaseModel):
    phone_number: str
    otp_code: str


class LoginRequest(BaseModel):
    phone_number: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class PaymentDecision(BaseModel):
    status: PaymentStatus
    notes: str | None = None


class ICReferenceUpsert(BaseModel):
    ic_code: str
    storage_size_gb: int
    storage_type: str
    configuration: str | None = None
    source_image: str


class RecognizeResponse(BaseModel):
    ic_code: str
    confidence: MatchConfidence
    storage_size_gb: int | None
    storage_type: str | None
    configuration: str | None


class UserOut(BaseModel):
    id: int
    phone_number: str
    is_active: bool
    otp_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True
