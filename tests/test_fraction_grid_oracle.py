import unittest
from fractions import Fraction
from tools.E700_fraction_grid_oracle import floor_fraction,ceil_fraction,grid,FractionGridOracle
from src.statistics.exact_char_prior import fit_prior

class Tests(unittest.TestCase):
    def test_floor(self):self.assertEqual(floor_fraction(Fraction(1,3)),0)
    def test_ceil(self):self.assertEqual(ceil_fraction(Fraction(1,3)),1)
    def test_exact_floor(self):self.assertEqual(floor_fraction(Fraction(7)),7)
    def test_exact_ceil(self):self.assertEqual(ceil_fraction(Fraction(7)),7)
    def test_left_grid(self):self.assertEqual(grid({'a':(1,1)},0,8),({'a':(128,128)},-7))
    def test_right_grid(self):self.assertEqual(grid({'a':(1023,1023)},0,8),({'a':(255,256)},2))
    def test_zero_grid(self):self.assertEqual(grid({'a':(0,0)},0,8),({'a':(0,0)},0))
    def test_single_exact(self):
        r=FractionGridOracle(fit_prior([],2,['A',' '])).bound('A',256);e=r['binary_exponent'];value=Fraction(r['lower_integer'],2**(-e));self.assertEqual(value,Fraction(1,16));self.assertEqual(r['lower_integer'],r['upper_integer'])
    def test_uniform_three(self):
        r=FractionGridOracle(fit_prior([],2,['A',' '])).bound('AAA',256);value=Fraction(r['lower_integer'],2**(-r['binary_exponent']));self.assertEqual(value,Fraction(5**2,2**12))
    def test_empty_rejected(self):
        with self.assertRaises(AssertionError):FractionGridOracle(fit_prior([],2,['A',' '])).bound('')
    def test_spaces_rejected(self):
        with self.assertRaises(AssertionError):FractionGridOracle(fit_prior([],2,['A',' '])).bound('A A')
    def test_peak(self):self.assertLessEqual(FractionGridOracle(fit_prior(['A A'],2,['A',' '])).bound('AAAA')['peak_forward_states'],2)
if __name__=='__main__':unittest.main()
