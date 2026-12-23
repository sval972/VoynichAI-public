import unittest
from src.imaging.delivered_frame_geometry import classify
class Cases(unittest.TestCase):
    def test_exact(self):self.assertTrue(classify((100,80),(100,80),dict(width=100,height=80))['admitted'])
    def test_landscape_scale(self):self.assertTrue(classify((100,80),(50,40),dict(width=100,height=80,maxWidth=50))['admitted'])
    def test_portrait_scale(self):self.assertTrue(classify((80,100),(40,50),dict(width=80,height=100))['admitted'])
    def test_rounding(self):self.assertTrue(classify((101,80),(50,40),dict(width=101,height=80))['admitted'])
    def test_wrong_aspect(self):self.assertFalse(classify((100,80),(50,30),dict(width=100,height=80))['admitted'])
    def test_upsampling(self):self.assertFalse(classify((100,80),(200,160),dict(width=100,height=80))['admitted'])
    def test_explicit_limit_contradiction(self):self.assertFalse(classify((100,80),(50,40),dict(width=100,height=80,maxWidth=40))['admitted'])
    def test_geometry_unknown_refused(self):self.assertFalse(classify((100,80),(50,40),{})['admitted'])
if __name__=='__main__':unittest.main()
