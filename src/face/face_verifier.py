"""Face verification: document photo vs live selfie.

Uses `face_recognition` (dlib) when installed, otherwise a weaker OpenCV fallback.
"""
import cv2
import numpy as np

import config
from src.models import ModuleResult, Finding
from src.ocr.preprocess import load_image
from src.utils.helpers import scale

try:
    import face_recognition
    HAVE_FR = True
except Exception:
    HAVE_FR = False


def _encode(img_bgr):
    rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    boxes = face_recognition.face_locations(rgb)
    if not boxes:
        return None
    # choose the largest face
    box = max(boxes, key=lambda b: (b[2] - b[0]) * (b[1] - b[3]))
    return face_recognition.face_encodings(rgb, [box])[0]


def _verify_dlib(doc, selfie):
    enc_doc, enc_selfie = _encode(doc), _encode(selfie)
    if enc_doc is None:
        return None, "no face found in document"
    if enc_selfie is None:
        return None, "no face found in selfie"
    distance = float(np.linalg.norm(enc_doc - enc_selfie))
    return distance, "dlib embedding distance"


def _largest_face_crop(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    faces = cascade.detectMultiScale(gray, 1.1, 5, minSize=(60, 60))
    if len(faces) == 0:
        return None
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    crop = cv2.resize(gray[y:y + h, x:x + w], (100, 100))
    return cv2.equalizeHist(crop)


def _verify_opencv(doc, selfie):
    a, b = _largest_face_crop(doc), _largest_face_crop(selfie)
    if a is None:
        return None, "no face found in document"
    if b is None:
        return None, "no face found in selfie"
    ha = cv2.calcHist([a], [0], None, [64], [0, 256])
    hb = cv2.calcHist([b], [0], None, [64], [0, 256])
    cv2.normalize(ha, ha)
    cv2.normalize(hb, hb)
    corr = float(cv2.compareHist(ha, hb, cv2.HISTCMP_CORREL))
    distance = 1.0 - max(0.0, corr)         # map to a distance-like value
    return distance, "OpenCV histogram fallback (low reliability)"


def verify_faces(document_path, selfie_path) -> ModuleResult:
    result = ModuleResult(module="face")
    doc, selfie = load_image(document_path), load_image(selfie_path)
    distance, method = _verify_dlib(doc, selfie) if HAVE_FR else _verify_opencv(doc, selfie)

    if distance is None:
        result.findings.append(Finding("face", "face_detected", False, "high", method))
        result.suspicion = 0.6
        return result

    matched = distance <= config.FACE_DISTANCE_MATCH
    result.findings.append(Finding("face", "face_match", matched, "high",
                                   f"distance={distance:.3f}, threshold={config.FACE_DISTANCE_MATCH} ({method})"))
    result.suspicion = scale(distance, 0.40, 0.75)
    result.extra = {"distance": round(distance, 4), "method": method, "matched": matched}
    return result
