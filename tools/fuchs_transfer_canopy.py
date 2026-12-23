"""Single-group canopy reader reusing the chapter-VI image algorithm unchanged."""
import json
from pathlib import Path
import cv2
import numpy as np
import fuchs_masked_impressions as original
from fuchs_transfer import attachments


def canopy(image, safe):
    # Custody records safe after inspecting the proposed crop for text.
    h, w = image.shape
    if w != 760:
        raise ValueError("expected frozen discovery derivative width")
    crop = image[int(h*.17):int(h*.46),int(w*.26):int(w*.71)]
    if not safe:
        return np.full(crop.shape, 255, dtype=np.uint8)
    local = cv2.GaussianBlur(crop,(0,0),6)
    return np.where(local.astype(int)-crop > 27,0,255).astype(np.uint8)


def run(case):
    case = Path(case)
    original.ROOT = case
    original.calculate(case)
    raw = json.loads((case/"locked_image_scores.json").read_bytes())
    return attachments({a:{b:triple[0] for b,triple in row.items()} for a,row in raw.items()})
