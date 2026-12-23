"""Predict through-parchment landmarks using only a distant strip of each photograph."""
from functools import lru_cache
from hashlib import sha256
import json

import cv2
import numpy as np
from PIL import Image

from tools.f49_tally import MANIFEST
from tools.folio_margin_image_survey import RECORD, WORK


# Centers of the large opening on 15 and 28, top of slit on 38, round sewing hole on 37.
# Coordinates refer to the verified 2026-11-27 survey crops, before any reflection.
MARKS = {15: ((382, 595), (476, 610)), 28: ((160, 890), (728, 877)),
         37: ((625, 885), (243, 889)), 38: ((230, 547), (642, 550))}


@lru_cache
def strip(group, side):
    if group not in MARKS or side not in ("r", "v"):
        raise ValueError("Only the four declared physical controls may be read")
    label = f"{group}{side}"
    scope = json.loads(MANIFEST.read_bytes())[f"f{group}"]
    if scope["split"] not in ("train", "validation") or f"f{label}" not in scope["pages"]:
        raise ValueError("Ineligible control side")
    row, = [r for r in json.loads(RECORD.read_bytes())["rows"] if r["label"] == label]
    path = WORK / (row["id"] + ".jpg")
    if sha256(path.read_bytes()).hexdigest() != row["sha256"]:
        raise ValueError("Changed source image")
    with Image.open(path) as im:
        gray = np.asarray(im.convert("L"))
    h, w = gray.shape
    # Reflect both views for left-side controls so every prediction extrapolates to the right.
    reverse = (group in (15, 28, 38)) != (side == "v")
    point = np.array(MARKS[group][int(side == "v")], dtype=float)
    if reverse:
        gray = gray[:, ::-1]
        point[0] = w - 1 - point[0]
    x0, x1, y0, y1 = round(0.15*w), round(0.45*w), round(0.10*h), round(0.88*h)
    if point[0] - x1 < 25:
        raise ValueError("Held mark insufficiently separated from fit")
    region = gray[y0:y1, x0:x1].copy()
    region = cv2.createCLAHE(clipLimit=2, tileGridSize=(6, 8)).apply(region)
    k, d = cv2.SIFT_create(nfeatures=3200, contrastThreshold=0.015).detectAndCompute(region, None)
    coords = np.array([p.pt for p in k], dtype=float) + [x0, y0]
    return coords, d, point, h


def evaluate(recto, verso):
    x, a, target, h = strip(recto, "r")
    y, b, observed, _ = strip(verso, "v")
    matcher = cv2.BFMatcher()
    def consistent(d1, d2):
        return {(m.queryIdx, m.trainIdx) for m, n in matcher.knnMatch(d1, d2, k=2)
                if m.distance < 0.8 * n.distance}
    pairs = sorted(consistent(a, b) & {(j, i) for i, j in consistent(b, a)})
    if len(pairs) < 6:
        return {"matches": len(pairs), "accepted": False}
    i, j = np.array(pairs).T
    cv2.setRNGSeed(87)
    transform, mask = cv2.estimateAffinePartial2D(
        y[j], x[i], method=cv2.RANSAC, ransacReprojThreshold=5, maxIters=4000,
        confidence=0.999, refineIters=10)
    if transform is None:
        return {"matches": len(pairs), "accepted": False}
    used = mask.ravel().astype(bool)
    span = np.ptp(x[i[used]], axis=0) / h
    scale = float(np.linalg.norm(transform[:, 0]))
    angle = float(np.degrees(np.arctan2(transform[1, 0], transform[0, 0])))
    accepted = bool(used.sum() >= 6 and np.all(span >= [0.05, 0.15]) and
                    0.85 <= scale <= 1.15 and abs(angle) <= 10)
    result = {"matches": len(pairs), "inliers": int(used.sum()), "span": span.tolist(),
              "scale": scale, "degrees": angle, "accepted": accepted}
    if accepted:
        projected = transform @ [*observed, 1.]
        result["error_fraction"] = float(np.linalg.norm(projected - target) / h)
        result["shifted_error_fraction"] = float(np.linalg.norm(projected - target - [0.06*h, 0]) / h)
    return result


if __name__ == "__main__":
    for r in MARKS:
        for v in MARKS:
            print(r, v, json.dumps(evaluate(r, v)))
