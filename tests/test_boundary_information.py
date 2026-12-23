import unittest
from src.statistics.boundary_information import information_decomposition as calc,word_order_signatures as words
class InformationTests(unittest.TestCase):
    def test_constant(self):self.assertEqual(calc([[5]],[0],[0])['total'],0)
    def test_independent(self):self.assertAlmostEqual(calc([[1,1],[1,1]],[0,1],[0,1])['total'],0)
    def test_diagonal(self):self.assertAlmostEqual(calc([[1,0],[0,1]],[0,1],[0,1])['total'],1)
    def test_antidiagonal(self):self.assertAlmostEqual(calc([[0,1],[1,0]],[0,1],[0,1])['total'],1)
    def test_class_only(self):self.assertEqual(calc([[1,0],[0,1]],[0,1],[0,1])['residual'],0)
    def test_mixed_C_to_y(self):
        r=calc([[1,0],[1,0],[0,1],[0,1]],[0,0,1,1],[0,0]);self.assertEqual((r['total'],r['residual'],r['within_fixed_classes'],r['mixed_C_to_y_given_D']),(1,1,0,1))
    def test_mixed_x_to_D(self):
        r=calc([[1,1,0,0],[0,0,1,1]],[0,0],[0,0,1,1]);self.assertEqual((r['residual'],r['within_fixed_classes'],r['mixed_x_to_D_given_C']),(1,0,1))
    def test_within(self):
        r=calc([[int(i==j) for j in range(4)] for i in range(4)],[0,0,1,1],[0,0,1,1]);self.assertEqual((r['total'],r['coarse'],r['within_fixed_classes']),(2,1,1))
    def test_zero_rows(self):self.assertEqual(calc([[1,0],[0,0]],[0,1],[0,1])['total'],0)
    def test_scale(self):
        a=calc([[1,2],[3,4]],[0,1],[0,1]);b=calc([[10,20],[30,40]],[0,1],[0,1]);self.assertEqual(a,b)
    def test_label_rename(self):self.assertEqual(calc([[1,2],[3,4]],[0,1],[0,1]),calc([[1,2],[3,4]],[8,9],[-3,-4]))
    def test_transpose(self):self.assertAlmostEqual(calc([[1,2,0],[4,0,1]],[0,1],[0,1,0])['total'],calc([[1,4],[2,0],[0,1]],[0,1,0],[0,1])['total'])
    def test_negative(self):
        with self.assertRaises(ValueError):calc([[1,-1]],[0],[0,1])
    def test_bool(self):
        with self.assertRaises(ValueError):calc([[True]],[0],[0])
    def test_float(self):
        with self.assertRaises(ValueError):calc([[1.0]],[0],[0])
    def test_allzero(self):
        with self.assertRaises(ValueError):calc([[0]],[0],[0])
    def test_ragged(self):
        with self.assertRaises(ValueError):calc([[1],[1,2]],[0,1],[0])
    def test_missing_class(self):
        with self.assertRaises(ValueError):calc([[1]],[0],[])
    def test_empty_words(self):
        with self.assertRaises(ValueError):words([])
    def test_empty_word(self):
        with self.assertRaises(ValueError):words(['A',''])
    def test_one_word(self):self.assertEqual(words(['ab'])['boundary_mi'],0)
    def test_permutation(self):
        a=words(['ax','by','az']);b=words(['by','ax','az']);self.assertEqual(a['initial_counts'],b['initial_counts']);self.assertNotEqual(a['boundary_mi'],b['boundary_mi'])
    def test_duplicate_inventory(self):self.assertEqual(words(['ab','ab','c'])['word_multiset'],{'ab':2,'c':1})
