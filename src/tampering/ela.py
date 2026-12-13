"""Error Level Analysis: re-compress as JPEG and measure residual differences."""
import io

import numpy as np
from PIL import Image, ImageChops

import config
from src.utils.helpers import scale


def error_level_analysis(path, quality: int = None):
    quality = quality or config.ELA_JPEG_QUALITY
    original = Image.open(path).convert("RGB")
    buffer = io.BytesIO()
    original.save(buffer, "JPEG", quality=quality)
    buffer.seek(0)
    resaved = Image.open(buffer)
    diff = np.asarray(ImageChops.difference(original, resaved)).astype(np.float32)
    gray = diff.mean(axis=2)
    p99 = float(np.percentile(gray, 99))
    mean = float(gray.mean())
    suspicion = scale(p99, config.ELA_P99_LOW, config.ELA_P99_HIGH)
    return {"ela_mean": round(mean, 3), "ela_p99": round(p99, 3), "suspicion": suspicion, "map": gray}
