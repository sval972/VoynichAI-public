import unittest
import numpy as np
from src.imaging.finer_bands import finer_features,recover_coarse,parameter_count
from src.imaging.line_ctc_control import features
class FinerBandTests(unittest.TestCase):
 def test_coarse_recovery_and_same_view(self):
  rng=np.random.default_rng(169)
  for shape in ((32,8),(51,33),(13,19),(32,1),(64,13)):
   gray=rng.integers(0,256,shape,dtype=np.uint8);mask=rng.random(shape)>.25;a,v=features(gray,mask);b,w=finer_features(gray,mask);np.testing.assert_array_equal(v,w);np.testing.assert_allclose(a,recover_coarse(b),rtol=0,atol=3e-16);self.assertEqual(a.shape[0],b.shape[0])
 def test_white_bias_and_empty_mask(self):
  for width in (1,3,6):
   gray=np.zeros((32,width),np.uint8);X,_=finer_features(gray,np.zeros_like(gray,bool));np.testing.assert_array_equal(X[:,:-1],0);np.testing.assert_array_equal(X[:,-1],1)
 def test_orientation_and_context(self):
  g=np.full((32,10),255,np.uint8);g[0:2,8:10]=0;X,v=finer_features(g,np.ones_like(g,bool));self.assertTrue(np.all(v[:2,:2]==0));self.assertEqual(X[0,32],1);self.assertEqual(X[1,16],1);self.assertEqual(X[2,0],1);self.assertEqual(X[0,:16].sum(),0)
 def test_vertical_collision_resolved(self):
  a=np.full((32,8),255,np.uint8);b=a.copy();a[0:2,2:4]=0;b[2:4,2:4]=0;m=np.ones_like(a,bool);np.testing.assert_array_equal(features(a,m)[0],features(b,m)[0]);self.assertFalse(np.array_equal(finer_features(a,m)[0],finer_features(b,m)[0]))
 def test_residual_vertical_collision(self):
  a=np.full((32,8),255,np.uint8);b=a.copy();a[0,2:4]=0;b[1,2:4]=0;m=np.ones_like(a,bool);np.testing.assert_array_equal(finer_features(a,m)[0],finer_features(b,m)[0]);self.assertFalse(np.array_equal(a,b))
 def test_residual_horizontal_collision(self):
  a=np.full((32,8),255,np.uint8);b=a.copy();a[:2,2]=0;b[:2,3]=0;m=np.ones_like(a,bool);np.testing.assert_array_equal(finer_features(a,m)[0],finer_features(b,m)[0]);self.assertFalse(np.array_equal(a,b))
 def test_parameter_counts(self):self.assertEqual(parameter_count(41,64),4574);self.assertEqual(parameter_count(81,41),4581)
 def test_input_preservation(self):
  g=np.arange(32*8,dtype=np.uint8).reshape(32,8);m=np.ones_like(g,bool);a=g.copy();b=m.copy();finer_features(g,m);np.testing.assert_array_equal(a,g);np.testing.assert_array_equal(b,m)
 def test_invalid_raster_mask_and_caps(self):
  for g,m in ((np.zeros((32,8),float),np.ones((32,8),bool)),(np.zeros((32,8),np.uint8),np.ones((32,8),np.uint8)),(np.zeros((32,1025),np.uint8),np.ones((32,1025),bool)),(np.zeros((32,8),np.uint8),np.ones((32,7),bool))):
   with self.assertRaises(ValueError):finer_features(g,m)
 def test_recovery_rejects_bad_dimensions_values_bias(self):
  for a in (np.zeros((1,81),float),np.ones((513,81),float),np.ones((1,80),float),np.ones((1,81),np.float32),np.full((1,81),np.nan)):
   with self.assertRaises(ValueError):recover_coarse(a)
 def test_parameter_rejection(self):
  for args in ((True,1),(81,0),(257,41),(81,41,31)):
   with self.assertRaises(ValueError):parameter_count(*args)
if __name__=='__main__':unittest.main()
