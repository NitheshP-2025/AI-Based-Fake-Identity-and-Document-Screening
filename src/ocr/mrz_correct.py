"""Position-aware correction of common OCR confusions in a TD3 MRZ.

Only swaps characters between the letter and digit classes according to what the
ICAO 9303 layout allows at each position (e.g. 'O' in a date field becomes '0',
'0' in a country code becomes 'O'). It never changes a digit into a different
digit, so a genuinely altered number is still caught by the checksums.
"""
import re
from typing import List, Tuple

TO_DIGIT = {"O": "0", "Q": "0", "D": "0", "I": "1", "L": "1", "Z": "2",
            "S": "5", "G": "6", "T": "7", "B": "8"}
TO_ALPHA = {"0": "O", "1": "I", "2": "Z", "5": "S", "6": "G", "8": "B"}

# (start, end, kind) for line 2.  kind: D = digit, A = alpha, X = leave alone
LINE2_LAYOUT = [
    (0, 9, "X"),      # document number
    (9, 10, "D"),     # its check digit
    (10, 13, "A"),    # nationality
    (13, 19, "D"),    # date of birth
    (19, 20, "D"),
    (21, 27, "D"),    # date of expiry
    (27, 28, "D"),
    (28, 42, "X"),    # personal number
    (42, 43, "DF"),   # personal number check (digit or filler)
    (43, 44, "D"),    # composite check
]


def _convert(ch: str, kind: str) -> str:
    if kind == "D" or kind == "DF":
        if kind == "DF" and ch == "<":
            return ch
        return TO_DIGIT.get(ch, ch)
    if kind == "A":
        return TO_ALPHA.get(ch, ch)
    return ch


def correct_td3(line1: str, line2: str) -> Tuple[str, str, List[str]]:
    notes: List[str] = []
    l1, l2 = list(line1), list(line2)

    # ---- line 1: country code and names are alphabetic ----
    for i in range(2, 44):
        new = TO_ALPHA.get(l1[i], l1[i])
        if new != l1[i]:
            notes.append(f"line1[{i}] {l1[i]!r} -> {new!r}")
            l1[i] = new
    s1 = "".join(l1)
    # filler '<' at the end of the name line is often read as a repeated letter (e.g. K)
    m = re.search(r"([A-Z])\1{3,}$", s1)
    if m:
        s1 = s1[:m.start()] + "<" * (len(s1) - m.start())
        notes.append(f"line1 trailing run of {m.group(1)!r} -> filler '<'")

    # ---- line 2: fix by field type ----
    for start, end, kind in LINE2_LAYOUT:
        for i in range(start, end):
            new = _convert(l2[i], kind)
            if new != l2[i]:
                notes.append(f"line2[{i}] {l2[i]!r} -> {new!r}")
                l2[i] = new
    return s1, "".join(l2), notes
