"""Integrated passport validator: checksums + date rules + field rules."""
from typing import Optional

from src.models import ModuleResult, Finding
from src.ocr.mrz_reader import parse_td3
from src.validation.mrz_checksum import validate_td3_checksums
from src.validation.date_rules import validate_dates
from src.validation.field_rules import validate_fields

SEVERITY_WEIGHT = {"low": 1.0, "medium": 2.0, "high": 4.0}


def validate_passport_mrz(line1: Optional[str], line2: Optional[str]) -> ModuleResult:
    result = ModuleResult(module="validation")
    if not line1 or not line2:
        result.findings.append(Finding("validation", "mrz_found", False, "high", "MRZ could not be read"))
        result.suspicion = 0.7
        return result

    fields = parse_td3(line1, line2)
    result.extra["fields"] = fields
    result.findings += validate_fields(fields, line1, line2)
    result.findings += validate_td3_checksums(line1, line2)
    result.findings += validate_dates(fields["birth_date"], fields["expiry_date"])

    total = sum(SEVERITY_WEIGHT[f.severity] for f in result.findings)
    failed = sum(SEVERITY_WEIGHT[f.severity] for f in result.findings if not f.passed)
    result.suspicion = failed / total if total else 0.0
    # Any failed high-severity check is a strong signal on its own
    if any((not f.passed) and f.severity == "high" for f in result.findings):
        result.suspicion = max(result.suspicion, 0.6)
    result.extra["failed_checks"] = [f.name for f in result.findings if not f.passed]
    return result
