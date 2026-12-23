import unittest
import numpy as np
from src.imaging.documented_uv_style import plate,jpeg85

class UVStyleTests(unittest.TestCase):
    def test_uniform_floor(self):
        for v in [0,128,255]:np.testing.assert_array_equal(plate(np.full((64,64),v,dtype=np.uint8)),np.full((64,64),18,dtype=np.uint8))
    def test_dark_spot_polarity(self):
        a=np.full((128,128),200,dtype=np.uint8);a[50:70,50:70]=20;p=plate(a)
        self.assertGreater(int(p[60,60]),int(p[5,5]));self.assertEqual(int(p.min()),18)
    def test_range_and_shape(self):
        a=np.arange(256,dtype=np.uint8).reshape(16,16);p=plate(a)
        self.assertEqual(p.dtype,np.uint8);self.assertEqual(p.shape,a.shape);self.assertGreaterEqual(int(p.min()),18)
    def test_saturated_arithmetic(self):
        a=np.full((128,128),255,dtype=np.uint8);a[60:68,60:68]=0
        self.assertEqual(int(plate(a).max()),255)
    def test_jpeg(self):
        a=np.full((64,64),18,dtype=np.uint8);p,b=jpeg85(a)
        self.assertTrue(b.startswith(b'\xff\xd8'));np.testing.assert_array_equal(p,a)
    def test_invalid(self):
        for a in [np.zeros((2,2),dtype=float),np.zeros((2,2,3),dtype=np.uint8),np.zeros((0,2),dtype=np.uint8)]:
            with self.assertRaises(ValueError):plate(a)

if __name__=='__main__':unittest.main()
