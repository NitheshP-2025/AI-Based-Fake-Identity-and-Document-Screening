"""Block-wise noise inconsistency check (spliced regions often carry different noise)."""
import cv2
import numpy as np

from src.ocr.preprocess import to_gray
from src.utils.helpers import scale


def noise_inconsistency(img, block: int = 32):
    gray = to_gray(img).astype(np.float32)
    lap = cv2.Laplacian(gray, cv2.CV_32F)
    h, w = lap.shape
    values = []
    for y in range(0, h - block, block):
        for x in range(0, w - block, block):
            values.append(float(lap[y:y + block, x:x + block].var()))
    if len(values) < 4:
        return {"log_var_std": 0.0, "suspicion": 0.0}
    logv = np.log1p(np.array(values))
    spread = float(logv.std())
    return {"log_var_std": round(spread, 3), "suspicion": scale(spread, 2.5, 5.0)}
