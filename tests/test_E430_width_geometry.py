import unittest
from PIL import Image
from tools.E430_width_geometry import widths,resized
class Fixtures(unittest.TestCase):
    def test_timing_row(self):self.assertEqual(widths(3396,526),(774,967));self.assertEqual((967+32)//8,124)
    def test_odd_rounding(self):self.assertEqual(widths(13,120),(13,16))
    def test_exact_ratio(self):self.assertEqual(widths(400,120),(400,500))
    def test_invalid(self):
        for pair in [(0,120),(1,0),(-1,2),(2.5,3),(1,1000)]:
            with self.assertRaises(ValueError):widths(*pair)
    def test_white(self):
        image,meta=resized(Image.new('L',(13,120),255));self.assertEqual(image.size,(16,120));self.assertEqual(image.getextrema(),(255,255));self.assertEqual(meta['expected_output_T'],6)
    def test_rgb(self):
        image,meta=resized(Image.new('RGB',(16,120),(255,0,0)));self.assertEqual(image.mode,'L');self.assertEqual(image.size,(20,120));self.assertEqual(image.getextrema(),(76,76))
if __name__=='__main__':unittest.main()
