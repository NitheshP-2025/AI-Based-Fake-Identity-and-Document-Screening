"""Locate and parse the Machine Readable Zone (TD3 passport format, 2 x 44 chars)."""
import re
from typing import Dict, List, Optional

import cv2
import pytesseract

import config
from src.ocr.preprocess import to_gray

if getattr(config, "TESSERACT_CMD", None):
    pytesseract.pytesseract.tesseract_cmd = config.TESSERACT_CMD

MRZ_WHITELIST = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789<"
MRZ_LINE_LEN = 44


def _clean(line: str) -> str:
    line = line.upper().replace(" ", "").replace("«", "<")
    return "".join(ch for ch in line if ch in MRZ_WHITELIST)


def _pad(line: str) -> str:
    return (line + "<" * MRZ_LINE_LEN)[:MRZ_LINE_LEN]


def read_mrz_lines(img) -> Optional[List[str]]:
    """OCR the bottom part of the document and return two 44-char MRZ lines, or None."""
    gray = to_gray(img)
    h = gray.shape[0]
    for frac in (0.25, 0.35, 0.45):
        crop = gray[int(h * (1 - frac)):, :]
        crop = cv2.resize(crop, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
        crop = cv2.threshold(crop, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
        cfg = f"--oem 3 --psm 6 -c tessedit_char_whitelist={MRZ_WHITELIST}"
        raw = pytesseract.image_to_string(crop, config=cfg)
        candidates = [_clean(l) for l in raw.splitlines()]
        candidates = [c for c in candidates if len(c) >= 30]
        if len(candidates) >= 2:
            lines = candidates[-2:]
            if lines[0].startswith("P"):
                return [_pad(lines[0]), _pad(lines[1])]
    return None


def parse_td3(line1: str, line2: str) -> Dict[str, str]:
    """Split TD3 MRZ lines into named fields (raw, no validation)."""
    line1, line2 = _pad(line1), _pad(line2)
    names = line1[5:].split("<<", 1)
    surname = names[0].replace("<", " ").strip()
    given = names[1].replace("<", " ").strip() if len(names) > 1 else ""
    return {
        "document_type": line1[0:2].replace("<", ""),
        "issuing_country": line1[2:5],
        "surname": surname,
        "given_names": given,
        "document_number": line2[0:9],
        "document_number_check": line2[9],
        "nationality": line2[10:13],
        "birth_date": line2[13:19],
        "birth_date_check": line2[19],
        "sex": line2[20],
        "expiry_date": line2[21:27],
        "expiry_date_check": line2[27],
        "personal_number": line2[28:42],
        "personal_number_check": line2[42],
        "composite_check": line2[43],
    }
