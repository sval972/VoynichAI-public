import unittest
import numpy as np
from src.imaging.fixed_frame_comparison import compare,luma


class FixedFrameComparisonTests(unittest.TestCase):
    def source(self):return np.random.default_rng(547).integers(0,256,(128,128,3),dtype=np.uint8)
    def test_exact(self):self.assertTrue(compare(self.source(),self.source())['exact_same_mode_and_pixels'])
    def test_positive(self):self.assertTrue(compare(self.source(),self.source())['limited_spatial_diagnostic'])
    def test_mirror(self):self.assertFalse(compare(self.source(),self.source()[:,::-1])['limited_spatial_diagnostic'])
    def test_roll(self):self.assertFalse(compare(self.source(),np.roll(self.source(),8,axis=0))['limited_spatial_diagnostic'])
    def test_different(self):self.assertFalse(compare(self.source(),np.zeros_like(self.source()))['limited_spatial_diagnostic'])
    def test_constant_undefined(self):self.assertIsNone(compare(np.zeros((32,32),np.uint8),np.zeros((32,32),np.uint8))['rows'][0]['correlation'])
    def test_l(self):self.assertTrue(compare(self.source()[:,:,0],self.source()[:,:,0])['limited_spatial_diagnostic'])
    def test_wrong_dimensions(self):
        with self.assertRaises(ValueError):compare(self.source(),self.source()[:64])
    def test_bad_mode(self):
        with self.assertRaises(ValueError):luma(np.zeros((3,3,4),np.uint8))
    def test_bad_depth(self):
        with self.assertRaises(ValueError):luma(np.zeros((3,3),np.uint16))
    def test_positive_noise(self):
        a=self.source();b=np.clip(a.astype(int)+np.random.default_rng(1).integers(-2,3,a.shape),0,255).astype(np.uint8);self.assertTrue(compare(a,b)['limited_spatial_diagnostic'])
    def test_no_input_mutation(self):
        a=self.source();old=a.copy();compare(a,a);self.assertTrue(np.array_equal(a,old))


if __name__=='__main__':unittest.main()
