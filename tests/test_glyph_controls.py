import unittest
import numpy as np
from PIL import Image
from src.imaging.glyph_controls import template_mask,shift_mask,render_control,features,decision,score,CLASSES
class GlyphControlTests(unittest.TestCase):
 def test_shapes_distinct(self):
  masks=[template_mask(x) for x in CLASSES]
  self.assertTrue(all(x.any() for x in masks))
  self.assertEqual(len({x.tobytes() for x in masks}),4)
 def test_translation_no_wrap(self):
  m=np.zeros((6,8),dtype=bool);m[0,7]=True;m[3,3]=True
  o=shift_mask(m,2,-1);self.assertEqual(np.argwhere(o).tolist(),[[2,5]])
 def test_inverse_shift_interior(self):
  m=template_mask('ring');np.testing.assert_array_equal(shift_mask(shift_mask(m,4,-4),-4,4),m)
 def test_invalid_shift(self):
  with self.assertRaises(ValueError):shift_mask(np.zeros((4,4),dtype=bool),4,0)
 def test_deterministic_noise(self):
  a,ra=render_control('ring',texture=12);b,rb=render_control('ring',texture=12)
  self.assertEqual(ra,rb);np.testing.assert_array_equal(np.asarray(a),np.asarray(b))
 def test_noise_background_only(self):
  a,r=render_control('ring',texture=12);g=np.asarray(a);m=template_mask('ring')
  self.assertTrue(np.all(g[m]==70));self.assertGreater(len(np.unique(g[~m])),1)
 def test_brightness_shift(self):
  a,_=render_control('ring',offset=-30);b,_=render_control('ring',offset=30)
  np.testing.assert_array_equal(np.asarray(b).astype(int)-np.asarray(a).astype(int),np.full((64,64),60))
 def test_stroke_monotonicity(self):
  ns=[render_control('hook',stroke=s)[1]['mask_pixels'] for s in ['erode','identity','dilate']]
  self.assertEqual(ns,sorted(ns));self.assertGreater(ns[0],0)
 def test_blank_constant_rejected(self):
  for o in [-30,0,30]:
   im,_=render_control('blank',offset=o);_,g=features(im);self.assertTrue(g['rejected'])
 def test_exact_template_recovery(self):
  ts={c:features(render_control(c)[0])[0] for c in CLASSES}
  for c in CLASSES:
   s=score(render_control(c)[0],ts)
   for rep,z in s['representations'].items():self.assertEqual(z['choice'],c);self.assertEqual(z['distances'][CLASSES.index(c)],0)
 def test_contrast_brightness_invariance(self):
  a=features(render_control('hook',offset=-30)[0])[0]['contrast'];b=features(render_control('hook',offset=30)[0])[0]['contrast'];np.testing.assert_array_equal(a,b)
 def test_centered_shift_invariance(self):
  a=features(render_control('hook')[0])[0]['centered-binary'];b=features(render_control('hook',dx=4)[0])[0]['centered-binary'];np.testing.assert_array_equal(a,b)
 def test_ties_do_not_force_class(self):self.assertIsNone(decision([1,1,2,3],False)['choice'])
 def test_gate_overrides_unique_distance(self):self.assertIsNone(decision([0,1,2,3],True)['choice'])
if __name__=='__main__':unittest.main()