import unittest
from collections import Counter
import numpy as np
from src.imaging.balanced_fit import BalancedCycles,empty_recipe,empty_raster
class BalancedFitTests(unittest.TestCase):
 def test_balanced_counts(self):
  s=BalancedCycles({'a':list(range(47)),'b':list(range(8))});c=Counter(g for _ in range(200) for g,i in s.next());self.assertEqual(c,{'a':1600,'b':1600})
 def test_cycle_coverage(self):
  s=BalancedCycles({'a':list(range(47))});c=Counter(i for _ in range(200) for g,i in s.next());self.assertEqual(len(c),47);self.assertEqual(set(c.values()),{34,35})
 def test_reproducible(self):
  a=BalancedCycles({'z':list(range(10)),'a':list(range(9))});b=BalancedCycles({'a':list(range(9)),'z':list(range(10))});self.assertEqual([a.next() for _ in range(10)],[b.next() for _ in range(10)])
 def test_reject_duplicates_and_small(self):
  for groups in ({'a':[0]*8},{'a':list(range(7))},{}):
   with self.assertRaises(ValueError):BalancedCycles(groups)
 def test_half_white_full_grid(self):
  rs=[empty_recipe(i,100) for i in range(24)];self.assertEqual(sum(r['family']=='white' for r in rs),12);self.assertEqual(len({(r['family'],r['amplitude']) for r in rs if r['family']!='white'}),12)
 def test_white_constant_exact(self):
  np.testing.assert_array_equal(empty_raster(empty_recipe(0,8)),np.full((32,16),255,dtype=np.uint8));np.testing.assert_array_equal(empty_raster(empty_recipe(1,8)),np.full((32,16),247,dtype=np.uint8))
 def test_ramp_endpoints(self):
  h=empty_raster(empty_recipe(7,8));self.assertTrue(np.all(h[:,0]==239));self.assertTrue(np.all(h[:,-1]==255));v=empty_raster(empty_recipe(13,8));self.assertTrue(np.all(v[0]==239));self.assertTrue(np.all(v[-1]==255))
 def test_noise_reproducible_nonconstant(self):
  r=empty_recipe(19,16);a=empty_raster(r);np.testing.assert_array_equal(a,empty_raster(r));self.assertGreater(np.unique(a).size,10)
 def test_bounds(self):
  for T in (0,513):
   with self.assertRaises(ValueError):empty_recipe(0,T)
  with self.assertRaises(ValueError):empty_recipe(-1,10)
if __name__=='__main__':unittest.main()
