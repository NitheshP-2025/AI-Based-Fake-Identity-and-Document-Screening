# AI-Based Fake Identity & Document Screening System

UNAI TECH Virtual Internship 2026 (AI & Automation).

Detects forged or suspicious identity documents using OCR, rule-based validation,
image-forensics tampering detection and face verification, combined into a risk score.

## Modules
1. **OCR extraction** - `src/ocr/`
2. **Document validation** - `src/validation/` (MRZ checksums, dates, field rules, Aadhaar Verhoeff, PAN)
3. **Tampering detection** - `src/tampering/` (ELA, metadata, copy-move, noise)
4. **Face verification** - `src/face/`
5. **Risk scoring, database, API** - `src/scoring/`, `src/database/`, `src/api/`

## Setup (Windows)
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python verify_env.py
```
Install Tesseract OCR and set `TESSERACT_CMD` in `config.py`.

## Run
```
python demos\demo_mrz.py
python demos\demo_ids.py
python main.py --document data\samples\passport.jpg --selfie data\samples\selfie.jpg --save
python -m src.api.app
```

## API
| Method | Route | Purpose |
|---|---|---|
| GET | /health | liveness |
| POST | /api/screen | multipart `document` (+ optional `selfie`) -> full report |
| POST | /api/validate-mrz | JSON `{line1, line2}` -> validation result |
| GET | /api/screenings | list saved screenings |
| GET | /api/screenings/<id> | one saved report |

## Notes
Tampering and face thresholds in `config.py` are heuristic starting points and should be calibrated on real samples.
