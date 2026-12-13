"""Demo: validate the ICAO 9303 specimen passport MRZ, then a tampered copy."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.validation.passport_validator import validate_passport_mrz

L1 = "P<UTOERIKSSON<<ANNA<MARIA<<<<<<<<<<<<<<<<<<<"
L2 = "L898902C36UTO7408122F1204159ZE184226B<<<<<10"
L2_TAMPERED = "L898902C36UTO7408122F1204159ZE184226B<<<<<11"


def show(title, l1, l2):
    res = validate_passport_mrz(l1, l2)
    print(f"\n=== {title} ===  suspicion={res.suspicion:.2f}")
    for f in res.findings:
        print(f"  [{'PASS' if f.passed else 'FAIL'}] {f.name}: {f.detail}")


show("Specimen MRZ", L1, L2)
show("Tampered composite digit", L1, L2_TAMPERED)
