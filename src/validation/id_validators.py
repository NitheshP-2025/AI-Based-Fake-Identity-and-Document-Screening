"""Validators for Indian ID numbers (Aadhaar via Verhoeff, PAN via structure)."""
import re

_D = [
    [0,1,2,3,4,5,6,7,8,9],[1,2,3,4,0,6,7,8,9,5],[2,3,4,0,1,7,8,9,5,6],
    [3,4,0,1,2,8,9,5,6,7],[4,0,1,2,3,9,5,6,7,8],[5,9,8,7,6,0,4,3,2,1],
    [6,5,9,8,7,1,0,4,3,2],[7,6,5,9,8,2,1,0,4,3],[8,7,6,5,9,3,2,1,0,4],
    [9,8,7,6,5,4,3,2,1,0],
]
_P = [
    [0,1,2,3,4,5,6,7,8,9],[1,5,7,6,2,8,3,0,9,4],[5,8,0,3,7,9,6,1,4,2],
    [8,9,1,6,0,4,3,5,2,7],[9,4,5,3,1,2,6,8,7,0],[4,2,8,6,5,7,3,9,0,1],
    [2,7,9,3,8,0,6,4,1,5],[7,0,4,6,9,1,3,2,5,8],
]


def verhoeff_valid(number: str) -> bool:
    if not number.isdigit():
        return False
    c = 0
    for i, ch in enumerate(reversed(number)):
        c = _D[c][_P[i % 8][int(ch)]]
    return c == 0


def validate_aadhaar(number: str) -> dict:
    digits = re.sub(r"\s", "", number)
    if not re.fullmatch(r"[2-9]\d{11}", digits):
        return {"valid": False, "reason": "must be 12 digits and not start with 0 or 1"}
    if not verhoeff_valid(digits):
        return {"valid": False, "reason": "Verhoeff checksum failed"}
    return {"valid": True, "reason": "OK"}


PAN_HOLDER_TYPES = set("PCHFATBLJG")


def validate_pan(pan: str) -> dict:
    pan = pan.strip().upper()
    if not re.fullmatch(r"[A-Z]{5}[0-9]{4}[A-Z]", pan):
        return {"valid": False, "reason": "format must be AAAAA9999A"}
    if pan[3] not in PAN_HOLDER_TYPES:
        return {"valid": False, "reason": f"invalid holder-type character {pan[3]!r}"}
    return {"valid": True, "reason": "OK"}
