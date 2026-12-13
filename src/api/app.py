"""Flask REST API + web dashboard for the screening system.

Run from the project root:  python -m src.api.app
Then open http://127.0.0.1:5000/
"""
import uuid
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

import config
from src.database import db
from src.pipeline import ScreeningPipeline

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = Flask(__name__)
pipeline = ScreeningPipeline()
ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}


def _save_upload(file_storage) -> Path:
    ext = Path(file_storage.filename).suffix.lower()
    if ext not in ALLOWED_EXT:
        raise ValueError(f"Unsupported file type: {ext}")
    path = config.UPLOAD_DIR / f"{uuid.uuid4().hex}{ext}"
    file_storage.save(path)
    return path


@app.get("/")
@app.get("/dashboard")
def dashboard():
    return send_from_directory(STATIC_DIR, "dashboard.html")


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.post("/api/screen")
def screen():
    if "document" not in request.files:
        return jsonify({"error": "multipart field 'document' is required"}), 400
    try:
        doc_path = _save_upload(request.files["document"])
        selfie = request.files.get("selfie")
        selfie_path = _save_upload(selfie) if selfie and selfie.filename else None
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    try:
        report = pipeline.screen(doc_path, selfie_path)
    except Exception as exc:  # surface pipeline errors to the dashboard
        return jsonify({"error": f"{type(exc).__name__}: {exc}"}), 500
    report["document"] = request.files["document"].filename or report["document"]
    report["id"] = db.save_report(report)
    return jsonify(report)


@app.post("/api/validate-mrz")
def validate_mrz():
    from src.validation.passport_validator import validate_passport_mrz
    body = request.get_json(silent=True) or {}
    l1, l2 = body.get("line1", ""), body.get("line2", "")
    return jsonify(validate_passport_mrz(l1, l2).to_dict())


@app.get("/api/screenings")
def screenings():
    return jsonify(db.list_screenings())


@app.get("/api/screenings/<int:screening_id>")
def screening_detail(screening_id):
    report = db.get_screening(screening_id)
    if report is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(report)


if __name__ == "__main__":
    db.init_db()
    app.run(host="127.0.0.1", port=5000, debug=True)
