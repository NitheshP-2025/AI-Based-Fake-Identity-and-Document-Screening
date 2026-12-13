"""General OCR text and field extraction (passport / Aadhaar / PAN style documents)."""
import re
from typing import Dict, List

import pytesseract

import config
from src.ocr.preprocess import preprocess

if getattr(config, "TESSERACT_CMD", None):
    pytesseract.pytesseract.tesseract_cmd = config.TESSERACT_CMD

DATE_RE = re.compile(r"\b(\d{2})[/\-.](\d{2})[/\-.](\d{4})\b")
AADHAAR_RE = re.compile(r"\b(\d{4})\s?(\d{4})\s?(\d{4})\b")
PAN_RE = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b")
PASSPORT_NO_RE = re.compile(r"\b[A-PR-WY][0-9]{7}\b")


def extract_text(img, lang: str = "eng") -> Dict:
    """Return full text and mean word confidence."""
    processed = preprocess(img)
    text = pytesseract.image_to_string(processed, lang=lang, config="--oem 3 --psm 6")
    data = pytesseract.image_to_data(processed, lang=lang, output_type=pytesseract.Output.DICT)
    confs = [int(c) for c in data["conf"] if str(c).lstrip("-").isdigit() and int(c) >= 0]
    mean_conf = sum(confs) / len(confs) if confs else 0.0
    return {"text": text, "mean_confidence": round(mean_conf, 2)}


def extract_fields(text: str) -> Dict[str, List[str]]:
    """Pull candidate identity fields out of raw OCR text."""
    upper = text.upper()
    return {
        "dates": ["/".join(m) for m in DATE_RE.findall(text)],
        "aadhaar_candidates": ["".join(m) for m in AADHAAR_RE.findall(text)],
        "pan_candidates": PAN_RE.findall(upper),
        "passport_number_candidates": PASSPORT_NO_RE.findall(upper),
    }
