from rapidfuzz import fuzz
from sqlalchemy.orm import Session

from app.models.models import ICReference, MatchConfidence


PARTIAL_THRESHOLD = 82


def match_ic_code(db: Session, candidates: list[str]):
    if not candidates:
        return None, MatchConfidence.NOT_FOUND, None

    refs = db.query(ICReference).all()
    refs_map = {ref.ic_code: ref for ref in refs}

    for code in candidates:
        if code in refs_map:
            return code, MatchConfidence.EXACT, refs_map[code]

    best_score = 0
    best_code = None
    best_ref = None
    for candidate in candidates:
        for code, ref in refs_map.items():
            score = fuzz.ratio(candidate, code)
            if score > best_score:
                best_score = score
                best_code = candidate
                best_ref = ref

    if best_score >= PARTIAL_THRESHOLD and best_ref:
        return best_code, MatchConfidence.PARTIAL, best_ref

    return candidates[0], MatchConfidence.NOT_FOUND, None
