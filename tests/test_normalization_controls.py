import unittest
import numpy as np
from src.imaging.normalization_controls import normalize_support
from src.imaging.glyph_controls import shift_mask
class NormalizationTests(unittest.TestCase):
 def masks(self):
  a=np.zeros((64,64),dtype=bool);a[14:49,29:34]=True;b=a.T.copy();return a,b
 def test_anisotropic_collision(self):
  a,b=self.masks();self.assertFalse(np.array_equal(a,b));np.testing.assert_array_equal(normalize_support(a,False),normalize_support(b,False))
 def test_aspect_orientation_distinction(self):
  a,b=self.masks();self.assertFalse(np.array_equal(normalize_support(a),normalize_support(b)))
 def test_translation_invariance(self):
  a,_=self.masks();np.testing.assert_array_equal(normalize_support(a),normalize_support(shift_mask(a,4,-4)))
 def test_empty_support(self):self.assertFalse(normalize_support(np.zeros((64,64),dtype=bool)).any())
 def test_rounding_dimensions(self):
  a=np.zeros((64,64),dtype=bool);a[14:49,24:39]=True;out=normalize_support(a);ys,xs=np.nonzero(out);self.assertEqual((len(set(xs)),len(set(ys))),(21,48))
 def test_extreme_aspect_min_one(self):
  a=np.zeros((64,64),dtype=bool);a[:,31]=True;out=normalize_support(a);ys,xs=np.nonzero(out);self.assertEqual((len(set(xs)),len(set(ys))),(1,48))
 def test_binary_and_centered(self):
  a,_=self.masks();out=normalize_support(a);self.assertEqual(set(np.unique(out)),{0.,1.});ys,xs=np.nonzero(out);self.assertEqual(min(ys),8);self.assertGreaterEqual(min(xs),8)
 def test_invalid_dtype(self):
  with self.assertRaises(ValueError):normalize_support(np.zeros((3,3)))
if __name__=='__main__':unittest.main()