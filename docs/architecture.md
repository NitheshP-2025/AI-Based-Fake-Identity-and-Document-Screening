# Architecture

```
 Upload (document [+ selfie])
        |
        v
  [ OCR module ] -- preprocess -> Tesseract -> field regex + MRZ reader
        |
        +--> [ Validation module ] -- ICAO checksums, date rules, field rules, Aadhaar/PAN
        |
        +--> [ Tampering module ] --- ELA, EXIF metadata, copy-move, noise analysis
        |
        +--> [ Face module ] -------- document photo vs selfie
        |
        v
  [ Risk scorer ] -> ACCEPT / REVIEW / REJECT
        |
        v
  [ SQLite DB ] <-> [ Flask REST API ] / [ CLI ]
```

| Module | Path |
|---|---|
| OCR extraction | src/ocr/ |
| Document validation | src/validation/ |
| Tampering detection | src/tampering/ |
| Face verification | src/face/ |
| Risk scoring | src/scoring/ |
| Database | src/database/ |
| REST API | src/api/ |
| Pipeline orchestration | src/pipeline.py |
