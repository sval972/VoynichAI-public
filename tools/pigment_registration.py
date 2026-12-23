"""Test distant-strip registration using broad pigment changes on known control sheets."""
import argparse
from functools import lru_cache
from hashlib import sha256
import json

import cv2
import numpy as np
from PIL import Image

from tools.f49_tally import MANIFEST
from tools.folio_margin_image_survey import RECORD, WORK
from tools.through_sheet_controls import MARKS


HELD = {11: ((445, 540), (438, 549)), 14: ((661, 356), (212, 361)),
        36: ((388, 1161), (484, 1167)), 52: ((579, 971), (316, 968))}
CONTROLS = MARKS | HELD


@lru_cache
def field(group, side):
    if group not in CONTROLS or side not in ("r", "v"):
        raise ValueError("Outside the control roster")
    label = f"{group}{side}"
    scope = json.loads(MANIFEST.read_bytes())[f"f{group}"]
    if scope["split"] not in ("train", "validation") or f"f{label}" not in scope["pages"]:
        raise ValueError("Ineligible control")
    row, = [r for r in json.loads(RECORD.read_bytes())["rows"] if r["label"] == label]
    path = WORK / (row["id"] + ".jpg")
    if sha256(path.read_bytes()).hexdigest() != row["sha256"]:
        raise ValueError("Changed control image")
    with Image.open(path) as image:
        w, h = image.size
        x, y = CONTROLS[group][side == "v"]
        flip = (group in (15, 28, 36, 38)) != (side == "v")
        if flip:
            x = w - 1 - x
        left, right = round(.15*w), round(.45*w)
        if x - right < 25:
            raise ValueError("Landmark inside fitting area")
        box = (w-right if flip else left, round(.1*h), w-left if flip else right, round(.88*h))
        strip = image.crop(box).convert("RGB")
        if flip:
            strip = strip.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        width, height = (max(1, round(d*320/h)) for d in strip.size)
        rgb = np.asarray(strip.resize((width, height), Image.Resampling.BOX), dtype=np.float32) + 1
    pigment = np.log(rgb[:, :, 1] / rgb[:, :, 0])
    signal = cv2.GaussianBlur(pigment, (0, 0), 1.3) - cv2.GaussianBlur(pigment, (0, 0), 12)
    return signal, np.array([(x-left)*320/h, (y-box[1])*320/h])


def register(r, v):
    recto, target = field(r, "r")
    verso, observed = field(v, "v")
    hh, ww = recto.shape
    center = np.array([(ww-1)/2, (hh-1)/2])
    yy, xx = np.mgrid[-83:84, -13:14].astype(np.float32)
    best = None
    for angle in (-6, -3, 0, 3, 6):
        radians = np.radians(angle)
        co, si = np.cos(radians), np.sin(radians)
        for scale in (0.92, 0.96, 1., 1.04, 1.08):
            # Map verso template offsets to the recto. Every sample stays in the fitting strip.
            matrix = np.array([[co, -si], [si, co]]) / scale
            x = (matrix[0, 0]*xx + matrix[0, 1]*yy + center[0]).astype(np.float32)
            y = (matrix[1, 0]*xx + matrix[1, 1]*yy + center[1]).astype(np.float32)
            if x.min() < 0 or x.max() >= ww-1 or y.min() < 0 or y.max() >= hh-1:
                continue
            patch = cv2.remap(recto, x, y, cv2.INTER_LINEAR)
            scores = cv2.matchTemplate(verso, patch, cv2.TM_CCOEFF_NORMED)
            _, score, _, at = cv2.minMaxLoc(scores)
            if best is None or score > best[0]:
                q = np.array(at) + [13, 83]
                predicted = center + matrix @ (observed-q)
                best = score, predicted, angle, scale
    if best is None:
        raise ValueError("No transform fits within the off-object strip")
    score, predicted, angle, scale = best
    return {"correlation": score, "error": float(np.linalg.norm(target-predicted)/320),
            "shifted_error": float(np.linalg.norm(target + [19.2, 0] - predicted)/320),
            "angle": angle, "scale": scale, "accepted": score >= 0.60}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--groups", type=int, nargs="+", default=list(MARKS))
    parser.add_argument("--held", action="store_true")
    args = parser.parse_args()
    groups = list(CONTROLS) if args.held else args.groups
    for r in groups:
        for v in groups:
            if not args.held or r in HELD or v in HELD:
                print(r, v, json.dumps(register(r, v)))
