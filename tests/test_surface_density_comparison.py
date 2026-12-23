from fractions import Fraction as F
import unittest
from src.statistics.surface_density_comparison import compare_probabilities as compare

class DensityTests(unittest.TestCase):
    def test_equal(self):self.assertEqual(compare(F(1,4),F(1,4))['canonical_gain_bits'],0)
    def test_equal_posterior(self):self.assertEqual(compare(F(1,4),F(1,4))['canonical_model_posterior_equal_labels'],F(1,2))
    def test_gain(self):self.assertEqual(compare(F(1,2),F(1,8))['canonical_gain_bits'],2)
    def test_reversal(self):self.assertEqual(compare(F(1,8),F(1,2))['canonical_gain_bits'],-2)
    def test_posterior(self):self.assertEqual(compare(F(1,2),F(1,8))['canonical_model_posterior_equal_labels'],F(4,5))
    def test_both_zero(self):self.assertEqual(compare(0,0)['comparison_status'],'BOTH_ZERO')
    def test_both_zero_undefined(self):self.assertIsNone(compare(0,0)['canonical_model_posterior_equal_labels'])
    def test_raw_zero(self):self.assertEqual(compare(F(1,8),0)['canonical_model_posterior_equal_labels'],1)
    def test_canonical_zero(self):self.assertEqual(compare(0,F(1,8))['canonical_model_posterior_equal_labels'],0)
    def test_infinite_loss_explicit(self):self.assertIsNone(compare(0,F(1,8))['canonical_nll_bits'])
    def test_no_fake_finite_gain(self):self.assertIsNone(compare(0,F(1,8))['canonical_gain_bits'])
    def test_negative(self):
        with self.assertRaises(ValueError):compare(F(-1,8),F(1,8))
    def test_above_one(self):
        with self.assertRaises(ValueError):compare(F(9,8),F(1,8))
    def test_very_small_exact(self):self.assertEqual(compare(F(1,2**3000),F(1,2**3001))['canonical_gain_bits'],1)

if __name__=='__main__':unittest.main()
