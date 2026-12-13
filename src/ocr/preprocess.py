"""Image preprocessing for OCR."""
import cv2
import numpy as np


def load_image(path):
    img = cv2.imread(str(path))
    if img is None:
        raise FileNotFoundError(f"Could not read image: {path}")
    return img


def to_gray(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img


def resize_for_ocr(gray, target_width=1600):
    h, w = gray.shape[:2]
    if w >= target_width:
        return gray
    ratio = target_width / float(w)
    return cv2.resize(gray, (target_width, int(h * ratio)), interpolation=cv2.INTER_CUBIC)


def deskew(gray, max_angle=15.0):
    inv = cv2.bitwise_not(gray)
    thr = cv2.threshold(inv, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
    coords = np.column_stack(np.where(thr > 0))
    if len(coords) < 50:
        return gray
    angle = cv2.minAreaRect(coords.astype(np.float32))[-1]
    if angle > 45:
        angle -= 90
    elif angle < -45:
        angle += 90
    angle = -angle
    if abs(angle) > max_angle:
        return gray
    h, w = gray.shape[:2]
    matrix = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
    return cv2.warpAffine(gray, matrix, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def binarize(gray):
    blur = cv2.GaussianBlur(gray, (3, 3), 0)
    return cv2.adaptiveThreshold(blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                 cv2.THRESH_BINARY, 31, 15)


def preprocess(img):
    gray = to_gray(img)
    gray = resize_for_ocr(gray)
    gray = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
    gray = deskew(gray)
    return binarize(gray)
