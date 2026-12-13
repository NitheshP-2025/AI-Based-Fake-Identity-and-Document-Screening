"""ICAO 9303 check-digit computation and TD3 MRZ verification."""
from typing import List

from src.models import Finding
from src.ocr.mrz_reader import parse_td3

WEIGHTS = (7, 3, 1)


def _char_value(ch: str) -> int:
    if ch.isdigit():
        return int(ch)
    if "A" <= ch <= "Z":
        return ord(ch) - ord("A") + 10
    if ch == "<":
        return 0
    raise ValueError(f"Invalid MRZ character: {ch!r}")


def compute_check_digit(data: str) -> int:
    total = 0
    for i, ch in enumerate(data):
        total += _char_value(ch) * WEIGHTS[i % 3]
    return total % 10


def verify_check_digit(data: str, check_char: str) -> bool:
    if check_char == "<":          # filler is allowed only for empty optional data
        return set(data) <= {"<"}
    if not check_char.isdigit():
        return False
    try:
        return compute_check_digit(data) == int(check_char)
    except ValueError:
        return False


def validate_td3_checksums(line1: str, line2: str) -> List[Finding]:
    f = parse_td3(line1, line2)
    line2 = (line2 + "<" * 44)[:44]
    composite_data = line2[0:10] + line2[13:20] + line2[21:43]

    checks = [
        ("document_number_checksum", f["document_number"], f["document_number_check"], "high"),
        ("birth_date_checksum", f["birth_date"], f["birth_date_check"], "high"),
        ("expiry_date_checksum", f["expiry_date"], f["expiry_date_check"], "high"),
        ("personal_number_checksum", f["personal_number"], f["personal_number_check"], "medium"),
        ("composite_checksum", composite_data, f["composite_check"], "high"),
    ]
    findings = []
    for name, data, check, severity in checks:
        ok = verify_check_digit(data, check)
        detail = "OK" if ok else f"mismatch (data={data!r}, printed={check!r})"
        findings.append(Finding("validation", name, ok, severity, detail))
    return findings
