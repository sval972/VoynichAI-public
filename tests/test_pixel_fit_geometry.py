import unittest,numpy as np
from PIL import Image
from src.imaging.pixel_fit_geometry import prepare_reading,reading_features,width_schedule,augmented_frames,three_views,pixel_input
from src.imaging.line_ctc_control import features
class Fixtures(unittest.TestCase):
 def test_odd_width_padding(self):
  gray=np.arange(32*7,dtype=np.uint8).reshape(32,7);r,X=prepare_reading(gray,np.ones_like(gray,bool));self.assertEqual(r.shape,(32,8));np.testing.assert_array_equal(r[:,:7],gray[:,::-1]);self.assertTrue(np.all(r[:,-1]==255));np.testing.assert_array_equal(X,features(gray,np.ones_like(gray,bool))[0])
 def test_mask(self):
  a=np.zeros((16,40),np.uint8);m=np.ones_like(a,bool);m[:,:5]=False;r,X=prepare_reading(a,m);b=a.copy();b[:,:5]=255;np.testing.assert_array_equal(X,features(b,np.ones_like(b,bool))[0]);self.assertTrue(X.flags.c_contiguous)
 def test_direction(self):
  a=np.full((32,12),255,np.uint8);a[:,0:2]=0;r,X=prepare_reading(a,np.ones_like(a,bool));self.assertTrue(np.all(r[:,-2:]==0));self.assertEqual(float(pixel_input(r)[0,0,0,-1]),1.)
 def test_schedule(self):self.assertEqual([width_schedule(n) for n in range(1,9)],['original','shrink','original','expand']*2)
 def test_frame_counts(self):self.assertEqual(augmented_frames(100,20,'shrink'),80);self.assertEqual(augmented_frames(100,20,'expand'),120)
 def test_named_clamps(self):self.assertEqual(augmented_frames(100,90,'shrink'),90);self.assertEqual(augmented_frames(500,20,'expand'),512)
 def test_views(self):
  a=np.tile(np.arange(40,dtype=np.uint8),(32,1));v=three_views(a,5);self.assertEqual([len(v[k]['X']) for k in ('original','shrink','expand')],[20,16,24]);np.testing.assert_array_equal(v['original']['reading'],a)
  for z in v.values():self.assertTrue(z['X'].flags.c_contiguous);self.assertTrue(pixel_input(z['reading']).flags.c_contiguous)
 def test_resize_bytes(self):
  a=np.random.default_rng(191003).integers(0,256,(32,40),dtype=np.uint8);v=three_views(a,5);np.testing.assert_array_equal(v['shrink']['reading'],np.array(Image.fromarray(a).resize((32,32),Image.Resampling.BILINEAR)))
 def test_empty(self):
  a=np.full((32,22),255,np.uint8);v=three_views(a,1)
  for z in v.values():self.assertTrue(np.all(z['X'][:,:-1]==0));self.assertTrue(np.all(z['X'][:,-1]==1));self.assertTrue(np.all(pixel_input(z['reading'])==0))
 def test_invalid(self):
  for n in (0,-1,True,1.5):
   with self.assertRaises(ValueError):width_schedule(n)
  for T,minimum,kind in [(513,1,'shrink'),(3,4,'expand'),(3,1,'unknown')]:
   with self.assertRaises(ValueError):augmented_frames(T,minimum,kind)
  with self.assertRaises(ValueError):reading_features(np.ones((32,7),np.uint8))
if __name__=='__main__':unittest.main()
