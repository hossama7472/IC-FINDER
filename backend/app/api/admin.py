from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.core.config import settings
from app.db.session import get_db
from app.models.models import AppSetting, ICReference, Payment, PaymentStatus, User
from app.schemas.schemas import ICReferenceUpsert, PaymentDecision, UserOut
from app.services.ocr_service import extract_ic_candidates

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return db.query(User).order_by(User.created_at.desc()).all()


@router.get("/payments")
def list_payments(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    rows = db.query(Payment).order_by(Payment.created_at.desc()).all()
    return [
        {
            "id": p.id,
            "user_id": p.user_id,
            "status": p.status.value,
            "screenshot": p.screenshot,
            "created_at": p.created_at,
        }
        for p in rows
    ]


@router.post("/payments/{payment_id}/decision")
def decide_payment(payment_id: int, body: PaymentDecision, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")

    payment.status = PaymentStatus(body.status.value)
    payment.notes = body.notes

    user = db.query(User).filter(User.id == payment.user_id).first()
    if body.status.value == "approved":
        user.is_active = True
    elif body.status.value == "rejected":
        user.is_active = False

    db.commit()
    return {"message": f"Payment {body.status.value}"}


@router.post("/ic-reference")
def upsert_ic(body: ICReferenceUpsert, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    existing = db.query(ICReference).filter(ICReference.ic_code == body.ic_code.upper()).first()
    if existing:
        existing.storage_size_gb = body.storage_size_gb
        existing.storage_type = body.storage_type
        existing.configuration = body.configuration
        existing.source_image = body.source_image
    else:
        db.add(
            ICReference(
                ic_code=body.ic_code.upper(),
                storage_size_gb=body.storage_size_gb,
                storage_type=body.storage_type,
                configuration=body.configuration,
                source_image=body.source_image,
            )
        )
    db.commit()
    return {"message": "IC reference saved"}


@router.post("/ic-reference/import-images")
def import_reference_images(
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    upload_dir = Path(settings.upload_dir) / "references"
    upload_dir.mkdir(parents=True, exist_ok=True)

    imported = 0
    for file in files:
        ext = Path(file.filename).suffix.lower() or ".jpg"
        path = upload_dir / f"ref_{uuid4().hex}{ext}"
        path.write_bytes(file.file.read())

        for code in extract_ic_candidates(path):
            exists = db.query(ICReference).filter(ICReference.ic_code == code).first()
            if not exists:
                db.add(
                    ICReference(
                        ic_code=code,
                        storage_size_gb=0,
                        storage_type="UNKNOWN",
                        configuration=None,
                        source_image=str(path),
                    )
                )
                imported += 1

    db.commit()
    return {
        "message": "OCR imported. Admin should verify and fill storage metadata for production accuracy.",
        "new_codes": imported,
    }


@router.put("/settings/subscription-price")
def set_subscription_price(price: float, currency: str = "USD", db: Session = Depends(get_db), _: User = Depends(require_admin)):
    settings_row = db.query(AppSetting).first()
    if not settings_row:
        settings_row = AppSetting(subscription_price=price, currency=currency)
        db.add(settings_row)
    else:
        settings_row.subscription_price = price
        settings_row.currency = currency
    db.commit()
    return {"subscription_price": settings_row.subscription_price, "currency": settings_row.currency}
