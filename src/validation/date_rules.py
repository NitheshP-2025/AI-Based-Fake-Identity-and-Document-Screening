"""Date plausibility rules for MRZ dates (YYMMDD)."""
from datetime import date
from typing import Optional

from src.models import Finding


def parse_mrz_date(value: str, kind: str, today: Optional[date] = None) -> Optional[date]:
    today = today or date.today()
    if len(value) != 6 or not value.isdigit():
        return None
    yy, mm, dd = int(value[:2]), int(value[2:4]), int(value[4:6])
    if kind == "birth":
        year = 1900 + yy if yy > today.year % 100 else 2000 + yy
    else:
        year = 2000 + yy
    try:
        return date(year, mm, dd)
    except ValueError:
        return None


def validate_dates(birth_raw: str, expiry_raw: str, today: Optional[date] = None):
    today = today or date.today()
    findings = []
    dob = parse_mrz_date(birth_raw, "birth", today)
    exp = parse_mrz_date(expiry_raw, "expiry", today)

    findings.append(Finding("validation", "birth_date_valid", dob is not None, "high",
                            "OK" if dob else f"invalid date {birth_raw!r}"))
    findings.append(Finding("validation", "expiry_date_valid", exp is not None, "high",
                            "OK" if exp else f"invalid date {expiry_raw!r}"))

    if dob:
        ok = dob < today
        findings.append(Finding("validation", "birth_in_past", ok, "high",
                                "OK" if ok else "date of birth is in the future"))
        age = (today - dob).days / 365.25
        ok = 0 <= age <= 120
        findings.append(Finding("validation", "age_plausible", ok, "medium", f"age ~ {age:.1f}"))
    if exp:
        ok = exp >= today
        findings.append(Finding("validation", "not_expired", ok, "medium",
                                "OK" if ok else f"expired on {exp.isoformat()}"))
    if dob and exp:
        ok = exp > dob
        findings.append(Finding("validation", "expiry_after_birth", ok, "high",
                                "OK" if ok else "expiry precedes birth"))
        validity_years = (exp - dob).days / 365.25
        if validity_years < 18:
            ok = True  # minors: shorter validity is normal
        findings.append(Finding("validation", "validity_span_plausible", validity_years <= 110, "low",
                                f"span ~ {validity_years:.1f} years"))
    return findings
