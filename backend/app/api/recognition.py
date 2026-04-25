from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import require_active_user
from app.core.config import settings
from app.db.session import get_db
from app.models.models import MatchConfidence, RecognitionLog, User
from app.schemas.schemas import RecognizeResponse
from app.services.matching_service import match_ic_code
from app.services.ocr_service import extract_ic_candidates

router = APIRouter(prefix="/recognition", tags=["recognition"])


@router.post("/scan", response_model=RecognizeResponse)
def recognize_board(
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(require_active_user),
):
    upload_dir = Path(settings.upload_dir) / "boards"
    upload_dir.mkdir(parents=True, exist_ok=True)
    ext = Path(image.filename).suffix.lower() or ".jpg"
    image_path = upload_dir / f"{user.id}_{uuid4().hex}{ext}"
    image_path.write_bytes(image.file.read())

    candidates = list(extract_ic_candidates(image_path))
    detected_code, confidence, ref = match_ic_code(db, candidates)

    log = RecognitionLog(
        user_id=user.id,
        uploaded_image=str(image_path),
        detected_ic_code=detected_code or "N/A",
        confidence=MatchConfidence(confidence.value),
        result_storage_size_gb=ref.storage_size_gb if ref else None,
        result_storage_type=ref.storage_type if ref else None,
        result_configuration=ref.configuration if ref else None,
    )
    db.add(log)
    db.commit()

    return RecognizeResponse(
        ic_code=detected_code or "N/A",
        confidence=confidence.value,
        storage_size_gb=ref.storage_size_gb if ref else None,
        storage_type=ref.storage_type if ref else None,
        configuration=ref.configuration if ref else None,
    )
