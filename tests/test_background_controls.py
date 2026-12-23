import unittest
import numpy as np
from src.imaging.background_controls import background,FAMILIES
class BackgroundTests(unittest.TestCase):
 def test_white_all(self):
  for T in (40,80,160,320):
   for f in FAMILIES:self.assertTrue(np.all(background(T,f,0)==255))
 def test_constant(self):self.assertTrue(np.all(background(40,'constant',24)==231))
 def test_horizontal(self):
  a=background(40,'horizontal_ramp',64);self.assertEqual(a[0,0],127);self.assertEqual(a[0,-1],255);self.assertTrue(np.all(a==a[0]))
 def test_vertical(self):
  a=background(40,'vertical_ramp',24);self.assertEqual(a[0,0],207);self.assertEqual(a[-1,0],255);self.assertTrue(np.all(a==a[:,0,None]))
 def test_noise_reproducible(self):self.assertTrue(np.array_equal(background(80,'Gaussian_noise',64),background(80,'Gaussian_noise',64)))
 def test_noise_seed(self):
  a=np.random.default_rng(156000+10000*40+300+8).normal(247,8,(32,80));self.assertTrue(np.array_equal(background(40,'Gaussian_noise',8),np.clip(np.rint(a),0,255).astype(np.uint8)))
 def test_shape_dtype(self):
  for f in FAMILIES:
   a=background(320,f,64);self.assertEqual(a.shape,(32,640));self.assertEqual(a.dtype,np.uint8)
 def test_cap(self):
  for args in [(41,'constant',0),(40,'unknown',0),(40,'constant',1)]:
   with self.assertRaises(ValueError):background(*args)
if __name__=='__main__':unittest.main()
