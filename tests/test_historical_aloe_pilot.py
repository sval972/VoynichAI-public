import unittest

from PIL import Image

from tools.historical_aloe_pilot import dark_pixels, jaccard


class HistoricalCropTests(unittest.TestCase):
    def test_contrast_and_overlap(self):
        crop = Image.frombytes("L", (4, 1), bytes([25, 50, 70, 125]))
        self.assertEqual(dark_pixels(crop, 0.25), {0, 1})
        self.assertEqual(dark_pixels(crop, 0.5), {0, 1, 2})
        self.assertAlmostEqual(jaccard({0, 1}, {1, 2}), 1 / 3)
