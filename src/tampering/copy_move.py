"""Copy-move forgery heuristic using ORB self-matching."""
import cv2
import numpy as np

import config
from src.ocr.preprocess import to_gray
from src.utils.helpers import clip01


def detect_copy_move(img):
    gray = to_gray(img)
    orb = cv2.ORB_create(nfeatures=2000)
    keypoints, descriptors = orb.detectAndCompute(gray, None)
    if descriptors is None or len(keypoints) < 20:
        return {"matches": 0, "suspicion": 0.0}

    matcher = cv2.BFMatcher(cv2.NORM_HAMMING)
    knn = matcher.knnMatch(descriptors, descriptors, k=3)
    count = 0
    for m in knn:
        if len(m) < 3:
            continue
        best, second = m[1], m[2]            # m[0] is the keypoint matched with itself
        if best.distance < 0.6 * second.distance:
            p1 = np.array(keypoints[best.queryIdx].pt)
            p2 = np.array(keypoints[best.trainIdx].pt)
            if np.linalg.norm(p1 - p2) > config.COPY_MOVE_MIN_DISTANCE_PX:
                count += 1
    return {"matches": count, "suspicion": clip01(count / config.COPY_MOVE_MATCH_SCALE)}
