"""Demo: Aadhaar (Verhoeff) and PAN validators."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.validation.id_validators import validate_aadhaar, validate_pan

for a in ["234567890124", "123456789012", "2345 6789 0123"]:
    print("Aadhaar", a, "->", validate_aadhaar(a))
for p in ["ABCPE1234F", "ABCXE1234F", "ABC1234567"]:
    print("PAN", p, "->", validate_pan(p))
