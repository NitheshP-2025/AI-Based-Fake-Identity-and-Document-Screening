# AI-Based Fake Identity & Document Screening System

An AI-assisted system that screens identity documents for signs of forgery. It combines OCR, rule-based validation, image-forensics tampering checks and face matching into a single 0-100 risk score with an **Accept / Review / Reject** verdict.

Built during the **UNAI TECH Virtual Internship 2026 (AI & Automation)**, based on a Smart India Hackathon problem statement.

---

## Why this project

Fake or tampered ID documents (passports, Aadhaar, PAN) are a common source of fraud in banking, hiring and onboarding, and manual checking is slow and error-prone. No single check catches every forgery, so this system runs several independent checks and combines them.

## Features

- **OCR extraction**: image preprocessing (denoise, deskew, threshold), Tesseract text extraction and passport MRZ reading.
- **OCR error correction**: position-aware fixes for common MRZ misreads (for example `O` read as `0`, filler `<` read as `K`). It only swaps letters and digits where the passport layout allows, so a genuinely altered digit is still caught.
- **Document validation**
  - ICAO 9303 MRZ check digits (document number, date of birth, expiry, personal number, composite)
  - Date rules (valid date, birth in the past, plausible age, expiry after birth, not expired)
  - Field rules (line length, allowed characters, country codes, sex code, name format)
  - Aadhaar validation (Verhoeff checksum) and PAN format validation
- **Tampering detection**: error level analysis (ELA), EXIF/metadata check, copy-move detection (ORB) and block-wise noise analysis.
- **Face verification**: document photo vs selfie, using `face_recognition` if installed and an OpenCV fallback otherwise.
- **Risk scoring**: weighted combination of module scores, with a hard-failure floor so one strong red flag cannot be averaged away.
- **Storage and interfaces**: SQLite database, Flask REST API, web dashboard and command-line tool.

## How it works

```
Document image (+ optional selfie)
        |
        v
   OCR + MRZ reading + OCR correction
        |
        +--> Validation  (checksums, dates, field rules)
        +--> Tampering   (ELA, metadata, copy-move, noise)
        +--> Face match  (document photo vs selfie)
        |
        v
   Risk scorer  -->  ACCEPT / REVIEW / REJECT
        |
        v
   SQLite  <-->  Flask API / Dashboard / CLI
```

### How the MRZ check digit works

1. Convert characters to numbers: digits keep their value, `A-Z` become `10-35`, and the filler `<` is `0`.
2. Multiply by the repeating weights `7, 3, 1`.
3. Add the products and take the remainder after dividing by `10`.

Example: date of birth `740812` gives `7*7 + 4*3 + 0*1 + 8*7 + 1*3 + 2*1 = 122`, and `122 mod 10 = 2`, which matches the printed check digit.

## Project structure

```
AIBasedFakeDocumentScreening/
├── main.py                  # command-line entry point
├── config.py                # paths, weights, thresholds
├── verify_env.py            # checks required libraries
├── requirements.txt
├── demos/
│   ├── demo_mrz.py          # MRZ validation demo (specimen + tampered)
│   ├── demo_ids.py          # Aadhaar / PAN demo
│   └── demo_pipeline.py     # full pipeline on an image
├── docs/architecture.md
├── data/
│   ├── samples/             # put test images here
│   └── uploads/             # files uploaded through the API
└── src/
    ├── pipeline.py          # orchestrates all modules
    ├── models.py            # Finding / ModuleResult data classes
    ├── ocr/                 # preprocess, extractor, mrz_reader, mrz_correct
    ├── validation/          # mrz_checksum, date_rules, field_rules,
    │                        # passport_validator, id_validators
    ├── tampering/           # ela, metadata_check, copy_move,
    │                        # noise_analysis, tamper_detector
    ├── face/                # face_verifier
    ├── scoring/             # risk_scorer
    ├── database/            # db (SQLite)
    ├── api/                 # app.py + static/dashboard.html
    └── utils/
```

## Getting started

### Prerequisites

- Python 3.9 or newer
- [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) installed (Windows build from UB Mannheim)

### Installation

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python verify_env.py
```

If Tesseract is not on your PATH, set `TESSERACT_CMD` in `config.py`, for example `C:\Program Files\Tesseract-OCR\tesseract.exe`.

Optional, for stronger face matching (needs dlib build tools): `pip install face_recognition`.

## Usage

### Web dashboard

```
python -m src.api.app
```

Open <http://127.0.0.1:5000/>, upload a document image (and optionally a selfie) and click **Run screening**. The page shows the verdict, per-module scores, every individual check and a history of saved screenings.

### Command line

```
python main.py --document data\samples\passport.jpg
python main.py --document data\samples\passport.jpg --selfie data\samples\selfie.jpg --save
python main.py --mrz "<LINE1>" "<LINE2>"
```

### Demos

```
python demos\demo_mrz.py
python demos\demo_ids.py
python demos\demo_pipeline.py data\samples\passport.jpg
```

### REST API

| Method | Route | Purpose |
|---|---|---|
| GET | `/` | Web dashboard |
| GET | `/health` | Liveness check |
| POST | `/api/screen` | Multipart `document` (+ optional `selfie`), returns the full report |
| POST | `/api/validate-mrz` | JSON `{line1, line2}`, returns the validation result |
| GET | `/api/screenings` | List saved screenings |
| GET | `/api/screenings/<id>` | One saved report |

## Configuration

Settings live in `config.py`:

- `WEIGHTS`: how much each module contributes to the final score
- `REVIEW_THRESHOLD` / `REJECT_THRESHOLD`: verdict cut-offs on the 0-100 scale
- ELA, copy-move and noise thresholds, and the list of suspicious editing software
- `FACE_DISTANCE_MATCH`: face-matching distance threshold

## Observed results

These come from manual runs during development, not from a labelled evaluation dataset.

- The ICAO specimen passport MRZ passes all structural and checksum checks. The only failed check is `not_expired`, which is correct because that specimen expired in 2012.
- Changing a single digit in the MRZ makes the composite checksum fail and raises the validation suspicion score from 0.03 to 0.60.
- On a test passport image, OCR misread three MRZ characters, which caused false checksum failures. After the correction step, all MRZ checks passed.

## Limitations

- Check digits detect inconsistent or carelessly edited data, not a forger who recalculates them. The system therefore adds image forensics and face matching.
- The MRZ is not yet compared with the printed text on the document.
- Tampering thresholds are uncalibrated starting values and can raise false alarms on clean, computer-generated images.
- Face verification needs testing with real photos, and the OpenCV fallback is low-reliability.
- No labelled benchmark has been run, so accuracy figures are not reported.

## Future work

- Compare MRZ fields with the printed fields (cross-check)
- Calibrate tampering thresholds on real specimen documents
- Test and tune face verification
- Add a watchlist (blacklist) check
- Add automated tests and a labelled evaluation set

## Author

**Nithesh Kumar P**, AI & Automation Intern, UNAI TECH Private Limited (2026)

## Disclaimer

This is an educational internship project. It is a screening aid and must not be used as the sole basis for accepting or rejecting a real identity document.
