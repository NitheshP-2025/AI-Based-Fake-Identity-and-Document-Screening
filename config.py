"""Central configuration for the screening system."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
DB_PATH = DATA_DIR / "screening.db"

# If Tesseract is not on PATH (typical on Windows), set the full path here:
TESSERACT_CMD = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Weights for combining module suspicion scores (renormalised if a module is absent)
WEIGHTS = {"validation": 0.40, "tampering": 0.35, "face": 0.25}

# Risk thresholds on a 0-100 scale
REVIEW_THRESHOLD = 35
REJECT_THRESHOLD = 65

# Tampering heuristics
ELA_JPEG_QUALITY = 90
ELA_P99_LOW = 20.0
ELA_P99_HIGH = 80.0
COPY_MOVE_MIN_DISTANCE_PX = 40
COPY_MOVE_MATCH_SCALE = 600
SUSPICIOUS_SOFTWARE = ["photoshop", "gimp", "paint.net", "pixlr", "canva", "snapseed", "lightroom", "affinity"]

# Face matching
FACE_DISTANCE_MATCH = 0.60

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
