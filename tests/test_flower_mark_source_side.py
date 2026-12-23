"""Independent check against ISOS masks and the frozen E2383 score file."""
from collections import Counter, defaultdict
from io import BytesIO
import json
import math
import unittest
import zipfile

import cv2
import numpy as np
from PIL import Image

from tools.bleed_source_intake import ARCHIVE, FIT, HELD, PAIRS, ROOT


def raster(archive, ms, face, suffix=""):
    member = f"Bleed-Through Database Images Update/{ms}.{face}{suffix}.tif"
    with Image.open(BytesIO(archive.read(member))) as image:
        return np.array(image.convert("L"))


def high_pass(gray):
    smooth = cv2.GaussianBlur(gray.astype("float32"), (0, 0), .7)
    return cv2.GaussianBlur(smooth, (0, 0), 6) - smooth


def feature_check(front, back, x, y):
    tile = front[y:y+64, x:x+64].astype(float)
    search = back[y-8:y+72, x-8:x+72].astype(float)
    mask = tile > max(6, np.percentile(tile, 90))
    support = np.pad(search >= max(4, .5*np.median(tile[mask])), 1)
    support = np.lib.stride_tricks.sliding_window_view(support, (3, 3)).any(axis=(-2, -1))
    centered = tile - tile.mean()
    scale = np.linalg.norm(centered)
    scores = []
    for i in range(17):
        for j in range(17):
            other = search[i:i+64, j:j+64]
            diff = other - other.mean()
            norm = np.linalg.norm(diff) * scale
            scores.append((np.sum(centered*diff)/norm if norm else 0,
                           np.maximum(other[mask], 0).mean(),
                           support[i:i+64, j:j+64][mask].mean()))
    affinity, contrast, coverage = np.max(scores, axis=0)
    return [affinity, math.log1p(contrast/tile[mask].mean()), coverage]


class HistoricalAudit(unittest.TestCase):
    def test_labels_features_and_verdict(self):
        folder = ROOT / "results" / "E2383"
        result = json.loads((folder / "historical.json").read_bytes())
        training = json.loads((folder / "development.json").read_bytes())
        model = training["model"]
        grouped = defaultdict(list)
        for row in result["windows"]:
            grouped[row["ms"], row["side"]].append(row)
        self.assertFalse(set(FIT) & {ms for ms, _ in grouped})
        self.assertEqual({ms for ms, _ in grouped}, set(HELD))
        counts = Counter()
        checked = set()
        with zipfile.ZipFile(ARCHIVE) as book:
            for (ms, face), rows in grouped.items():
                mate, = [side for pair in PAIRS[ms] if face in pair for side in pair if side != face]
                foreground = raster(book, ms, face, ".gt") == 0
                reverse = raster(book, ms, mate, ".gt") == 0
                front = high_pass(raster(book, ms, face))
                back = high_pass(raster(book, ms, mate))
                bands = Counter()
                self.assertEqual(len(rows), len({(r["x"], r["y"]) for r in rows}))
                for r in rows:
                    x, y, label = r["x"], r["y"], r["label"]
                    window = np.s_[y:y+64, x:x+64]
                    a, b = foreground[window].sum(), reverse[window].sum()
                    self.assertLessEqual(max(a, b), 1638)
                    if label == "no_front":
                        self.assertFalse(foreground[y-2:y+66, x-2:x+66].any())
                        self.assertGreaterEqual(b, 60)
                    else:
                        self.assertGreaterEqual(a, 60)
                        self.assertTrue(b >= 60 if label == "crowded" else label == "clear" and b <= 4)
                    band = sum(np.percentile(front[window], 95) > k for k in (12, 24, 48, 96))
                    self.assertEqual(band, r["band"])
                    bands[band, label] += 1
                    if (ms, label) not in checked:
                        np.testing.assert_allclose(feature_check(front, back, x, y), r["features"], atol=2e-5)
                        checked.add((ms, label))
                    logit = model["beta"][0] + sum(
                        w*(v-c)/s for w, v, c, s in zip(
                            model["beta"][1:], r["features"], model["center"], model["spread"], strict=True))
                    prob = 1/(1+math.exp(-logit))
                    self.assertAlmostEqual(prob, r["probability"])
                    self.assertEqual(prob >= training["cutoff"], r["local"])
                    counts[ms, label, r["local"]] += 1
                for band in range(5):
                    self.assertEqual(bands[band, "no_front"], bands[band, "crowded"])
                    self.assertLessEqual(bands[band, "clear"], bands[band, "crowded"])
                    self.assertLessEqual(bands[band, "crowded"], 4)
        for ms, per_ms in result["by_ms"].items():
            for label, (called, total) in per_ms.items():
                self.assertEqual((called, total), (counts[ms, label, True],
                                 counts[ms, label, False] + counts[ms, label, True]))
            self.assertLess(2*per_ms["crowded"][0], per_ms["crowded"][1])
        self.assertEqual(result["totals"], {"crowded": [1, 152], "no_front": [0, 152], "clear": [9, 104]})
        self.assertFalse(result["passed"])
        self.assertEqual(result["passing_ms"], [])
        ranks = sorted(result["windows"], key=lambda r: r["probability"], reverse=True)
        self.assertEqual(len(ranks), len({r["probability"] for r in ranks}))
        best = Counter()
        for row in ranks:
            if row["label"] == "no_front" and best["no_front"] == 7:
                break
            best[row["label"]] += 1
        self.assertEqual(best, {"no_front": 7, "crowded": 24, "clear": 64})
