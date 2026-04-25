from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import settings
from app.db.session import get_db
from app.models.models import Payment, PaymentStatus, User

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("/submit")
def submit_payment(
    screenshot: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    upload_dir = Path(settings.upload_dir) / "payments"
    upload_dir.mkdir(parents=True, exist_ok=True)
    ext = Path(screenshot.filename).suffix.lower() or ".jpg"
    filename = upload_dir / f"{user.id}_{uuid4().hex}{ext}"
    filename.write_bytes(screenshot.file.read())

    payment = Payment(user_id=user.id, screenshot=str(filename), status=PaymentStatus.PENDING)
    db.add(payment)
    db.commit()
    return {"message": "Payment proof uploaded", "status": payment.status.value}
