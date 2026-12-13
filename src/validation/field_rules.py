"""Structural rules for MRZ fields."""
import re
from typing import Dict, List

from src.models import Finding

ALLOWED = re.compile(r"^[A-Z0-9<]+$")


def validate_fields(fields: Dict[str, str], line1: str, line2: str) -> List[Finding]:
    out = []

    ok = len(line1) == 44 and len(line2) == 44
    out.append(Finding("validation", "line_length_44", ok, "high",
                       "OK" if ok else f"lengths {len(line1)}/{len(line2)}"))

    ok = bool(ALLOWED.match(line1)) and bool(ALLOWED.match(line2))
    out.append(Finding("validation", "allowed_characters", ok, "high",
                       "OK" if ok else "contains characters outside A-Z, 0-9, <"))

    ok = fields["document_type"].startswith("P")
    out.append(Finding("validation", "document_type_passport", ok, "medium", fields["document_type"] or "?"))

    for key in ("issuing_country", "nationality"):
        ok = bool(re.fullmatch(r"[A-Z<]{3}", fields[key]))
        out.append(Finding("validation", f"{key}_format", ok, "medium", fields[key]))

    ok = fields["sex"] in ("M", "F", "<")
    out.append(Finding("validation", "sex_code", ok, "low", fields["sex"]))

    ok = bool(re.fullmatch(r"[A-Z0-9<]{9}", fields["document_number"])) and fields["document_number"] != "<" * 9
    out.append(Finding("validation", "document_number_format", ok, "high", fields["document_number"]))

    ok = bool(re.fullmatch(r"[A-Z ]+", fields["surname"] or ""))
    out.append(Finding("validation", "surname_alphabetic", ok, "medium", fields["surname"]))

    ok = bool(re.fullmatch(r"[A-Z ]*", fields["given_names"]))
    out.append(Finding("validation", "given_names_alphabetic", ok, "low", fields["given_names"]))
    return out
