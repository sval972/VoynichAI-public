import unittest
import numpy as np
from src.imaging.nuisance_controls import render_nuisance,nuisance_mask
from src.imaging.glyph_controls import render_control,template_mask
class NuisanceTests(unittest.TestCase):
 def test_zero_nuisance_original(self):
  for c in ['ring','hook','stem','double-hook']:np.testing.assert_array_equal(np.asarray(render_nuisance(c)[0]),np.asarray(render_control(c)[0]))
 def test_deterministic_recipe(self):
  a,ra=render_nuisance('hook',angle=10,shear=.12,blur=.8,contrast=40,texture=12,slope=24);b,rb=render_nuisance('hook',angle=10,shear=.12,blur=.8,contrast=40,texture=12,slope=24);self.assertEqual(ra,rb);np.testing.assert_array_equal(np.asarray(a),np.asarray(b))
 def test_gradient_endpoints(self):
  a,_=render_nuisance('blank',slope=60);g=np.asarray(a);self.assertEqual(int(g[0,0]),180);self.assertEqual(int(g[0,63]),240)
 def test_contrast_levels(self):
  for contrast in [40,80,140]:
   a,_=render_nuisance('ring',contrast=contrast);g=np.asarray(a);self.assertTrue(np.all(g[template_mask('ring')]==210-contrast));self.assertTrue(np.all(g[~template_mask('ring')]==210))
 def test_rotation_changes_direction(self):
  a=nuisance_mask('stem',-10,0,0);b=nuisance_mask('stem',10,0,0);self.assertFalse(np.array_equal(a,b));self.assertGreater(a.sum(),30)
 def test_shear_changes_support(self):self.assertFalse(np.array_equal(nuisance_mask('stem',0,.12,0),template_mask('stem')))
 def test_blur_soft_edges(self):
  a=nuisance_mask('ring',0,0,.8);self.assertTrue(((a>0)&(a<1)).any());self.assertTrue(np.all((a>=0)&(a<=1)))
 def test_blank_alpha(self):self.assertFalse(nuisance_mask('blank',10,.12,.8).any())
 def test_gray_range(self):
  a,r=render_nuisance('double-hook',contrast=140,texture=12,slope=60);self.assertGreaterEqual(r['gray_min'],0);self.assertLessEqual(r['gray_max'],255)
 def test_unknown_parameters_rejected(self):
  with self.assertRaises(ValueError):render_nuisance('ring',contrast=10)
if __name__=='__main__':unittest.main()