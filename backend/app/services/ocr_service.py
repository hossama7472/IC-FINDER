import re
from pathlib import Path
from typing import Iterable

import pytesseract
from PIL import Image


IC_PATTERN = re.compile(r"[A-Z0-9]{4,}")


def extract_raw_text(image_path: Path) -> str:
    image = Image.open(image_path)
    return pytesseract.image_to_string(image)


def normalize_tokens(text: str) -> list[str]:
    cleaned = text.upper().replace(" ", "")
    tokens = IC_PATTERN.findall(cleaned)
    # common OCR corrections
    replacements = {"O": "0", "I": "1", "S": "5"}
    normalized: list[str] = []
    for token in tokens:
        fixed = "".join(replacements.get(ch, ch) for ch in token)
        normalized.append(fixed)
    return sorted(set(normalized))


def extract_ic_candidates(image_path: Path) -> Iterable[str]:
    raw = extract_raw_text(image_path)
    return normalize_tokens(raw)
