import unittest
from fractions import Fraction as F
from src.statistics.length_scaling_certificates import rescale,compare
class Scaling(unittest.TestCase):
    def test_identity(self):self.assertEqual(rescale(F(7,9),120,1),F(7,9))
    def test_empty_length(self):self.assertEqual(rescale(F(7,9),0,F(1,23)),F(7,9))
    def test_zero_mass(self):self.assertEqual(rescale(0,500,23),0)
    def test_fraction_exact(self):self.assertEqual(rescale(F(8,5),2,F(1,2)),F(2,5))
    def test_equal_length_relation(self):
        for scale in (F(1,23),F(1),F(23)):self.assertEqual(compare(2,3,120,120,scale)['relation'],'selected_above')
    def test_length_can_reverse(self):
        self.assertEqual(compare(F(8,5),F(6,5),2,1,1)['relation'],'truth_above');self.assertEqual(compare(F(8,5),F(6,5),2,1,F(1,2))['relation'],'selected_above')
    def test_length_can_reverse_other_way(self):self.assertEqual(compare(1,2,1,2,F(1,3))['relation'],'truth_above')
    def test_tie_retained(self):self.assertEqual(compare(2,2,120,120,F(1,23))['relation'],'tie')
    def test_path_sum_same_string(self):self.assertEqual(rescale(F(4,5),2,F(1,2))+rescale(F(4,5),2,F(1,2)),rescale(F(8,5),2,F(1,2)))
    def test_separate_stream_product(self):self.assertEqual(rescale(F(3,5),2,3)*rescale(F(2,7),3,3),rescale(F(6,35),5,3))
    def test_inverse_scaling(self):self.assertEqual(rescale(rescale(F(7,11),50,23),50,F(1,23)),F(7,11))
    def test_composition(self):self.assertEqual(rescale(rescale(F(7,11),30,F(2,3)),30,F(5,7)),rescale(F(7,11),30,F(10,21)))
    def test_invalid_mass(self):
        for mass in (True,-1,.5,None):
            with self.assertRaises(ValueError):rescale(mass,2,1)
    def test_invalid_length(self):
        for length in (True,-1,.5,None):
            with self.assertRaises(ValueError):rescale(1,length,1)
    def test_invalid_scale(self):
        for scale in (True,0,-1,.5,None):
            with self.assertRaises(ValueError):rescale(1,2,scale)
    def test_large_integer_exact(self):self.assertEqual(rescale(1,500,23).denominator,1)
if __name__=='__main__':unittest.main()
