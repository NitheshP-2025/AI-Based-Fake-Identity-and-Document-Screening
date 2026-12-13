"""Checks that the required libraries import correctly."""
import importlib

MODULES = ["cv2", "numpy", "PIL", "pytesseract", "flask", "sqlite3"]
OPTIONAL = ["face_recognition"]

for name in MODULES:
    try:
        importlib.import_module(name)
        print(f"[OK]       {name}")
    except Exception as exc:
        print(f"[MISSING]  {name}: {exc}")

for name in OPTIONAL:
    try:
        importlib.import_module(name)
        print(f"[OK]       {name} (optional)")
    except Exception:
        print(f"[SKIPPED]  {name} (optional - OpenCV fallback will be used)")
