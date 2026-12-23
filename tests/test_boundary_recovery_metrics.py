import unittest
from fractions import Fraction
from src.statistics.exact_char_prior import read_fraction
from src.statistics.boundary_recovery_metrics import cut_metrics,boundary_scores
class Tests(unittest.TestCase):
    def test_perfect(self):self.assertEqual(read_fraction(cut_metrics([2,4],[2,4],4)['boundary_F1']),1)
    def test_no_guesses(self):
        r=cut_metrics([4],[2,4],4);self.assertIsNone(r['boundary_precision']);self.assertEqual(read_fraction(r['boundary_recall']),0);self.assertEqual(read_fraction(r['boundary_F1']),0)
    def test_no_reference_boundaries(self):self.assertIsNone(cut_metrics([2,4],[4],4)['boundary_recall'])
    def test_both_no_boundaries(self):self.assertIsNone(cut_metrics([4],[4],4)['boundary_F1'])
    def test_disjoint_boundaries(self):self.assertEqual(cut_metrics([1,4],[2,4],4)['boundary_false_positives'],1)
    def test_partial_overlap(self):
        r=cut_metrics([1,2,4],[2,3,4],4);self.assertEqual((r['boundary_true_positives'],r['boundary_false_positives'],r['boundary_false_negatives']),(1,1,1))
    def test_partial_F1(self):self.assertEqual(read_fraction(cut_metrics([1,2,4],[2,3,4],4)['boundary_F1']),Fraction(1,2))
    def test_token_spans_not_boundary_count(self):self.assertEqual(cut_metrics([1,2,4],[2,3,4],4)['matching_token_spans'],0)
    def test_repeated_forms_position_matters(self):self.assertEqual(cut_metrics([2,4,6],[2,4,6],6)['matching_token_spans'],3)
    def test_empty_rejected(self):
        with self.assertRaises(ValueError):cut_metrics([],[4],4)
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):cut_metrics([2,2,4],[4],4)
    def test_unsorted_rejected(self):
        with self.assertRaises(ValueError):cut_metrics([3,2,4],[4],4)
    def test_final_missing_rejected(self):
        with self.assertRaises(ValueError):cut_metrics([2],[4],4)
    def test_zero_rejected(self):
        with self.assertRaises(ValueError):cut_metrics([0,4],[4],4)
    def test_bool_rejected(self):
        with self.assertRaises(ValueError):cut_metrics([True,4],[4],4)
    def test_negative_counts_rejected(self):
        with self.assertRaises(ValueError):boundary_scores(-1,0,0)
    def test_micro_counts(self):self.assertEqual(read_fraction(boundary_scores(3,1,2)['boundary_F1']),Fraction(2,3))
    def test_exact_flag(self):self.assertFalse(cut_metrics([1,4],[2,4],4)['exact_cut_list_match'])
if __name__=='__main__':unittest.main()
