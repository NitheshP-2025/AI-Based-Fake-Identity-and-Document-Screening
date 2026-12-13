"""End-to-end screening pipeline: OCR -> validation -> tampering -> face -> risk score."""
from pathlib import Path
from typing import Optional, List

from src.models import ModuleResult
from src.ocr.preprocess import load_image
from src.ocr.extractor import extract_text, extract_fields
from src.ocr.mrz_reader import read_mrz_lines
from src.ocr.mrz_correct import correct_td3
from src.validation.passport_validator import validate_passport_mrz
from src.tampering.tamper_detector import detect_tampering
from src.face.face_verifier import verify_faces
from src.scoring.risk_scorer import compute_risk
from src.utils.logger import get_logger

log = get_logger("pipeline")


class ScreeningPipeline:
    def screen(self, document_path, selfie_path: Optional[str] = None,
               mrz_lines: Optional[List[str]] = None) -> dict:
        document_path = str(document_path)
        report = {"document": Path(document_path).name, "modules": {}}
        results = {}

        # 1. OCR
        log.info("Running OCR")
        img = load_image(document_path)
        ocr = extract_text(img)
        report["ocr"] = {"mean_confidence": ocr["mean_confidence"],
                         "fields": extract_fields(ocr["text"]),
                         "text_preview": ocr["text"][:500]}
        corrections = []
        report["mrz_lines_raw"] = None
        if mrz_lines is None:
            mrz_lines = read_mrz_lines(img)
            report["mrz_lines_raw"] = mrz_lines
            if mrz_lines:
                c1, c2, corrections = correct_td3(mrz_lines[0], mrz_lines[1])
                mrz_lines = [c1, c2]
        report["mrz_lines"] = mrz_lines
        report["mrz_corrections"] = corrections

        # 2. Validation
        log.info("Validating document")
        l1, l2 = (mrz_lines or [None, None])[:2]
        results["validation"] = validate_passport_mrz(l1, l2)

        # 3. Tampering
        log.info("Checking for tampering")
        results["tampering"] = detect_tampering(document_path)

        # 4. Face verification (optional)
        if selfie_path:
            log.info("Verifying face")
            results["face"] = verify_faces(document_path, selfie_path)

        # 5. Risk score
        report["modules"] = {k: v.to_dict() for k, v in results.items()}
        report["risk"] = compute_risk(results)
        return report
