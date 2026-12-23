from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from PIL import Image

from tools.aloe_copy_admission import ROOT, SOURCES, checked, comparison


class DonorAudit(unittest.TestCase):
    def test_all_historical_comparisons(self):
        cached = ROOT / "tmp"
        source = checked("eggli_aloe_2024.pdf", SOURCES["eggli_aloe_2024"][0])
        rectangles = {
            "Marini": ("page_30.png", (110, 505, 181, 554)),
            "Calzolari": ("page_19.png", (201, 815, 268, 905)),
            "Roccabonella": ("page_19.png", (155, 376, 307, 510)),
            "Michiel": ("page_19.png", (532, 446, 680, 509)),
        }
        arrays = {}
        with TemporaryDirectory(dir=cached) as directory:
            result = comparison(source, directory)
            for name, (filename, box) in rectangles.items():
                with Image.open(Path(directory) / filename) as img:
                    arrays[name] = np.asarray(img.crop(box).convert("L").resize((48, 32), Image.Resampling.BILINEAR))
        for fraction, scores in result:
            masks = {}
            for name, array in arrays.items():
                flat = np.sort(array.ravel()).astype(float)
                low, high = flat[[int(flat.size * 0.05), int(flat.size * 0.85)]]
                masks[name] = array <= low + fraction * (high - low)
            for name, actual in scores.items():
                for index, mask in enumerate((masks[name], np.fliplr(masks[name]))):
                    query = masks["Marini"]
                    expected = (query & mask).sum() / (query | mask).sum()
                    self.assertAlmostEqual(actual[index], expected, places=14)
