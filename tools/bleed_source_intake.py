"""Count comparable historical windows using the ISOS manual foreground masks."""
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import zipfile

import cv2
import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "tmp" / "isos_bleed_2014.zip"
PAIRS = {
    "AC.MSBMMM": [("90r", "90v")], "FH.IP": [("7r", "7v")],
    "NLI.MSG18": [("147", "148"), ("361", "362")], "NLI.MSG311": [("265", "266")],
    "NUIG.LSdh18": [("153", "154"), ("155", "156")], "NUIM.MSM86": [("13", "14")],
    "NUIM.MSR68": [("80", "81")], "RIA.MSCiii3": [("301r", "301v"), ("420r", "420v")],
    "TCD.1436": [("81", "82")], "TCD.MS1333": [("9", "10")], "TCD.MS1343": [("59", "60")],
    "TCD.MS1435": [("147", "148")], "UCD.AddIM14": [("386", "387"), ("726", "727")],
    "UCD.MSA13": [("xxv", "xxvi")], "UCD.MSA15": [("5", "6"), ("37", "38")],
    "UCD.MSA20": [("127r", "127v")], "UCD.MSA29": [("12r", "12v"), ("119r", "119v"), ("121r", "121v")],
    "UCD.MSA33": [("87", "88")],
}
ORDER = sorted(PAIRS, key=lambda name: sha256(name.encode()).digest())
FIT = ORDER[:6]
HELD = ORDER[6:]


def images(book, ms, side):
    def read(suffix):
        name = f"Bleed-Through Database Images Update/{ms}.{side}{suffix}.tif"
        with Image.open(BytesIO(book.read(name))) as im:
            if im.mode not in ("1", "L"):
                raise ValueError(f"Unexpected grayscale image type on {name}")
            return np.array(im.convert("L"))
    gray, mask = read(""), read(".gt")
    if gray.shape != mask.shape or not np.all((mask == 0) | (mask == 255)):
        raise ValueError("Unexpected manual foreground mask")
    return gray, mask == 0


def darkness(gray):
    smoothed = cv2.GaussianBlur(gray.astype(np.float32), (0, 0), 0.7)
    return cv2.GaussianBlur(smoothed, (0, 0), 6.0) - smoothed


def visible(part):
    mask = part > max(6.0, np.percentile(part, 90))
    if mask.sum() < 40:
        return None
    _, _, stats, _ = cv2.connectedComponentsWithStats(mask.astype("uint8"))
    if not any(w >= 3 and h >= 5 and area >= 12 for x, y, w, h, area in stats[1:]):
        return None
    return mask


def candidates(code, front, back, dark):
    buckets = defaultdict(list)
    for y in range(16, front.shape[0]-79, 80):
        for x in range(16, front.shape[1]-79, 80):
            patch = np.s_[y:y+64, x:x+64]
            a, b = int(front[patch].sum()), int(back[patch].sum())
            if a > 1638 or b > 1638:
                continue
            if a >= 60 and b >= 60:
                label = "crowded"
            elif a >= 60 and b <= 4:
                label = "clear"
            elif not front[y-2:y+66, x-2:x+66].any() and b >= 60:
                label = "no_front"
            else:
                continue
            sample = dark[patch]
            if visible(sample) is None:
                continue
            band = int(np.searchsorted([12, 24, 48, 96], np.percentile(sample, 95)))
            key = sha256(f"{code}/{x}/{y}".encode()).digest()
            buckets[band, label].append((key, x, y))
    # Match the two primary classes; clear-background examples are additional controls.
    selected = []
    for band in range(5):
        classes = ("no_front", "crowded", "clear")
        n = min(4, len(buckets[band, "no_front"]), len(buckets[band, "crowded"]))
        for c in classes:
            for _, x, y in sorted(buckets[band, c])[:n]:
                selected.append((x, y, band, c))
    return selected


def sides(book, ms):
    for first, second in PAIRS[ms]:
        a, amask = images(book, ms, first)
        b, bmask = images(book, ms, second)
        if a.shape != b.shape:
            raise ValueError("Unequal registered faces")
        for name, front, back, foreground, reverse in (
            (first, a, b, amask, bmask), (second, b, a, bmask, amask)
        ):
            dark = darkness(front)
            yield name, dark, darkness(back), candidates(ms+"."+name, foreground, reverse, dark)


if __name__ == "__main__":
    with zipfile.ZipFile(ARCHIVE) as book:
        for ms in ORDER:
            totals = Counter(c for name, dark, back, selected in sides(book, ms) for x, y, band, c in selected)
            print("fit" if ms in FIT else "held", ms, dict(totals))
