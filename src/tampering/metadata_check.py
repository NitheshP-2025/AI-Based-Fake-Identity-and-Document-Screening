"""EXIF / metadata inspection for signs of editing software."""
from PIL import Image
from PIL.ExifTags import TAGS

import config


def inspect_metadata(path):
    img = Image.open(path)
    exif = img.getexif() or {}
    readable = {TAGS.get(k, str(k)): str(v) for k, v in exif.items()}
    software = readable.get("Software", "").lower()
    flagged = [s for s in config.SUSPICIOUS_SOFTWARE if s in software]
    modified = readable.get("DateTime")
    original = readable.get("DateTimeOriginal")
    date_mismatch = bool(modified and original and modified != original)

    suspicion = 0.0
    if flagged:
        suspicion = 0.8
    elif date_mismatch:
        suspicion = 0.4
    return {
        "software": readable.get("Software", ""),
        "flagged_software": flagged,
        "date_mismatch": date_mismatch,
        "has_exif": bool(readable),
        "suspicion": suspicion,
    }
