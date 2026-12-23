import unittest,copy
from fractions import Fraction
from src.statistics.exact_char_prior import fit_prior
from src.statistics.scaled_boundary_interval import ScaledBoundaryInterval,multiply_outward,normalize_intervals,interval_fractions,compare_intervals
from tools.E698_exhaustive_boundary_oracle import enumerate_renderings,result_from_rows

def model():return fit_prior(['A B','ABA'],2,['A','B',' '])
def r(lo,hi,e=0):return dict(lower_integer=lo,upper_integer=hi,binary_exponent=e)
class Tests(unittest.TestCase):
    def test_floor_ceil(self):self.assertEqual(multiply_outward((1,1),1,3),(0,1))
    def test_exact_product(self):self.assertEqual(multiply_outward((12,15),2,3),(8,10))
    def test_zero_product(self):self.assertEqual(multiply_outward((1,2),0,3),(0,0))
    def test_bad_fraction(self):
        with self.assertRaises(ValueError):multiply_outward((0,1),1,0)
    def test_bad_bounds(self):
        with self.assertRaises(ValueError):multiply_outward((2,1),1,1)
    def test_bool_rejected(self):
        with self.assertRaises(ValueError):multiply_outward((True,1),1,1)
    def test_normalize_left(self):self.assertEqual(normalize_intervals({'a':(1,1)},0,8),({'a':(128,128)},-7))
    def test_normalize_right(self):self.assertEqual(normalize_intervals({'a':(1023,1023)},0,8),({'a':(255,256)},2))
    def test_zero_state(self):self.assertEqual(normalize_intervals({'a':(0,0)},0,8),({'a':(0,0)},0))
    def test_common_exponent(self):self.assertEqual(normalize_intervals({'a':(1,1),'b':(2,2)},0,8)[1],-6)
    def test_positive_exponent(self):self.assertEqual(interval_fractions(r(2,3,5)),(Fraction(64),Fraction(96)))
    def test_negative_exponent(self):self.assertEqual(interval_fractions(r(2,3,-5)),(Fraction(1,16),Fraction(3,32)))
    def test_compare_gt(self):self.assertEqual(compare_intervals(r(3,4),r(1,2)),'GT')
    def test_compare_lt(self):self.assertEqual(compare_intervals(r(1,2),r(3,4)),'LT')
    def test_compare_overlap(self):self.assertEqual(compare_intervals(r(1,3),r(2,4)),'UNRESOLVED_OVERLAP')
    def test_equal_not_unique(self):self.assertEqual(compare_intervals(r(1,1),r(1,1)),'UNRESOLVED_OVERLAP')
    def test_touching_unresolved(self):self.assertEqual(compare_intervals(r(1,2),r(2,3)),'UNRESOLVED_OVERLAP')
    def test_extreme_exponents(self):self.assertEqual(compare_intervals(r(1,2,10000),r(1,2,-10000)),'GT')
    def test_explicit_precision(self):
        with self.assertRaises(ValueError):ScaledBoundaryInterval(model()).bound('AB',7)
    def test_noninteger_precision(self):
        with self.assertRaises(ValueError):ScaledBoundaryInterval(model()).bound('AB',8.0)
    def test_empty_rejected(self):
        with self.assertRaises(ValueError):ScaledBoundaryInterval(model()).bound('')
    def test_space_rejected(self):
        with self.assertRaises(ValueError):ScaledBoundaryInterval(model()).bound('A B')
    def test_unknown_rejected(self):
        with self.assertRaises(ValueError):ScaledBoundaryInterval(model()).bound('Z')
    def test_exact_containment(self):
        m=model();value=result_from_rows(enumerate_renderings('ABABA',m))['marginal_probability'];value=Fraction(int(value['numerator']),int(value['denominator']))
        for bits in [8,16,32,64,128,256]:lo,hi=interval_fractions(ScaledBoundaryInterval(m).bound('ABABA',bits));self.assertLessEqual(lo,value);self.assertLessEqual(value,hi)
    def test_dyadic_uniform_exact(self):
        m=fit_prior([],2,['A',' ']);v=Fraction(1,4)**5*(1+Fraction(1,4))**3;self.assertEqual(interval_fractions(ScaledBoundaryInterval(m).bound('AAAA',256)),(v,v))
    def test_immutable(self):
        m=model();old=copy.deepcopy(m);ScaledBoundaryInterval(m).bound('ABABA');self.assertEqual(m,old)
    def test_unicode(self):
        m=fit_prior(['ا ب'],2,['ا','ب',' ']);self.assertTrue(ScaledBoundaryInterval(m).bound('اب')['all_rounding_outward'])
if __name__=='__main__':unittest.main()
