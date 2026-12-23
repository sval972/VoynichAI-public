import unittest
from fractions import Fraction as F
from src.statistics.iid_detection_ceiling import chi_square,rational_sqrt_bracket,iid_power_ceiling
class IIDCeilingTests(unittest.TestCase):
 def test_identical_rows(self):r=iid_power_ceiling((F(1,3),F(2,3)),(F(1,3),F(2,3)),512);self.assertEqual(r['product_chi_square'],0);self.assertEqual(r['refusal_power_upper'],F(1,20))
 def test_zero_samples(self):r=iid_power_ceiling((F(1,4),F(3,4)),(F(1,2),F(1,2)),0);self.assertEqual(r['total_variation_upper'],0)
 def test_chi_square_two_forms(self):q=(F(1,4),F(3,4));p=(F(1,2),F(1,2));self.assertEqual(chi_square(q,p),F(1,4));self.assertEqual(chi_square(q,p),sum((b*b/a for b,a in zip(q,p)),F())-1)
 def test_root_bracket(self):
  for x in (F(0),F(1,4),F(2),F(1,10**100),F(10**100)):
   lo,hi=rational_sqrt_bracket(x);self.assertLessEqual(lo*lo,x);self.assertGreaterEqual(hi*hi,x);self.assertLessEqual(hi-lo,F(1,10**12))
 def test_clipping_and_true_zero(self):r=iid_power_ceiling((1,0),(F(1,100),F(99,100)),512);self.assertEqual(r['refusal_power_upper'],1)
 def test_invalid_rows(self):
  for q,p in (((),()),((.5,.5),(F(1,2),F(1,2))),((True,0),(1,0)),((1,0),(0,1)),((F(1,2),),(1,)),((1,),(F(1,2),F(1,2)))):
   with self.assertRaises(ValueError):chi_square(q,p)
 def test_invalid_counts_alpha_scale(self):
  for n in (True,-1,.5):
   with self.assertRaises(ValueError):iid_power_ceiling((1,),(1,),n)
  for alpha in (True,-1,2,.05):
   with self.assertRaises(ValueError):iid_power_ceiling((1,),(1,),1,alpha)
  for scale in (True,0,.5):
   with self.assertRaises(ValueError):rational_sqrt_bracket(F(1),scale)
 def test_input_retention_and_permutation(self):q=[F(1,4),F(3,4)];p=[F(1,2),F(1,2)];before=(q[:],p[:]);self.assertEqual(iid_power_ceiling(q,p,10),iid_power_ceiling(q[::-1],p[::-1],10));self.assertEqual((q,p),before)
