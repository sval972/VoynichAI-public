import unittest
from fractions import Fraction as F
from src.statistics.respacing_accounting import *
class RespacingAccountingTests(unittest.TestCase):
 def test_empty(self):self.assertEqual(visible_distribution(0,F(17,36),F(3,100)),{0:F(1)})
 def test_single(self):self.assertEqual(visible_distribution(1,F(17,36),F(3,100)),{1:F(1)})
 def test_two(self):self.assertEqual(ordinary_distribution(2,F(1,2)),{1:F(1,2),2:F(1,2)})
 def test_three(self):self.assertEqual(ordinary_distribution(3,F(1,2)),{2:F(3,4),3:F(1,4)})
 def test_no_space_loss(self):self.assertEqual(visible_distribution(6,F(1,2),0),ordinary_distribution(6,F(1,2)))
 def test_all_space_loss(self):self.assertEqual(visible_distribution(6,F(1,2),1),{1:F(1)})
 def test_all_unigrams(self):self.assertEqual(ordinary_distribution(7,1),{7:F(1)})
 def test_all_bigrams(self):self.assertEqual(ordinary_distribution(7,0),{4:F(1)})
 def test_moments(self):
  p=visible_distribution(6,F(1,2),F(1,3));m=sum(k*v for k,v in p.items());v=sum(k*k*p for k,p in p.items())-m*m;self.assertEqual((m,v),(moment_accounting(6,F(1,2),F(1,3))['visible_mean'],moment_accounting(6,F(1,2),F(1,3))['visible_variance']))
 def test_single_matches_distribution(self):
  for n in range(10):
   for r in (F(0),F(3,100),F(1)):self.assertEqual(single_visible_probability(n,F(17,36),r),visible_distribution(n,F(17,36),r).get(1,F(0)))
 def test_invalid_length(self):
  for n in (-1,513,True,1.0):
   with self.assertRaises(ValueError):ordinary_distribution(n,F(1,2))
 def test_invalid_probability(self):
  for p in (F(-1),F(2),.5,True):
   with self.assertRaises(ValueError):visible_distribution(4,p,F(1,2))
if __name__=='__main__':unittest.main()
