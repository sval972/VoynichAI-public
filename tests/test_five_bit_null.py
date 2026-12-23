import unittest
from fractions import Fraction
from src.statistics.five_bit_null import bit_codes,covariance as C,variance as V,asymptotic_slope as S
A=('00000','11111');B=('00101','11010');U=tuple(format(i,'05b') for i in range(32))
class BitNullControls(unittest.TestCase):
 def test_constant_neighbor(self):self.assertEqual(C(A,1),Fraction(4,5))
 def test_constant_five_window(self):self.assertEqual(V(A,5),17)
 def test_mixed_long_window(self):self.assertEqual(V(B,100),Fraction(108,5))
 def test_uniform_null(self):self.assertEqual(V(U,100),100)
 def test_no_long_covariance(self):self.assertTrue(all(C(b,h)==0 for b in (A,B,U) for h in range(5,41)))
 def test_slope_distinct(self):self.assertEqual((S(A),S(B),S(U)),(5,Fraction(1,5),1))
 def test_zero_window(self):self.assertEqual(V(A,0),0)
 def test_duplicate(self):
  with self.assertRaises(ValueError):bit_codes(('00000','00000'))
 def test_length(self):
  with self.assertRaises(ValueError):bit_codes(('0000','1111'))
 def test_alphabet(self):
  with self.assertRaises(ValueError):bit_codes(('0000x','11111'))
 def test_mean(self):
  with self.assertRaises(ValueError):bit_codes(('00000','00111'))
 def test_window_contract(self):
  for x in (-1,True,1001):
   with self.assertRaises(ValueError):V(A,x)
if __name__=='__main__':unittest.main()
