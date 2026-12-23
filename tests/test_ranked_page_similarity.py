import unittest
from fractions import Fraction
from src.statistics.ranked_page_similarity import squared_cosine,pair_profile,ordered_stats,all_orders

class TestRankedPageSimilarity(unittest.TestCase):
    def test_identity(self):self.assertEqual(squared_cosine((2,3),(2,3)),1)
    def test_orthogonal(self):self.assertEqual(squared_cosine((1,0),(0,1)),0)
    def test_hand_dot(self):self.assertEqual(squared_cosine((1,2),(2,1)),Fraction(16,25))
    def test_symmetry(self):self.assertEqual(squared_cosine((1,3),(5,2)),squared_cosine((5,2),(1,3)))
    def test_scalar(self):self.assertEqual(squared_cosine((2,5),(7,1)),squared_cosine((14,35),(91,13)))
    def test_zero_undefined(self):
        with self.assertRaises(ValueError):squared_cosine((0,0),(1,2))
    def test_negative_rejected(self):
        with self.assertRaises(ValueError):squared_cosine((-1,1),(1,2))
    def test_noninteger_rejected(self):
        with self.assertRaises(ValueError):squared_cosine((1.0,2),(1,2))
    def test_bool_rejected(self):
        with self.assertRaises(ValueError):squared_cosine((True,2),(1,2))
    def test_dimension_rejected(self):
        with self.assertRaises(ValueError):squared_cosine((1,2),(1,2,3))
    def test_empty_rejected(self):
        with self.assertRaises(ValueError):squared_cosine((),())
    def test_order_rejected(self):
        with self.assertRaises(ValueError):ordered_stats([(1,1),(2,1)],[0,0])
    def test_topics_rejected(self):
        with self.assertRaises(ValueError):ordered_stats([(1,1),(2,1)],[0,1],[0])
    def test_permutation_rank_invariant(self):
        v=[(4,1),(3,2),(1,4)];p=pair_profile(v)
        self.assertEqual(p,pair_profile(v[::-1]));self.assertEqual(len(set(r['profile_sha256'] for r in all_orders(v))),1)
    def test_reversal_and_order_difference(self):
        v=[(10,1),(9,1),(1,10)];a=ordered_stats(v,[0,1,2]);b=ordered_stats(v,[2,1,0]);c=ordered_stats(v,[0,2,1])
        self.assertEqual(a['adjacent_squared_cosine_sum'],b['adjacent_squared_cosine_sum']);self.assertNotEqual(a['adjacent_squared_cosine_sum'],c['adjacent_squared_cosine_sum'])
    def test_topic_labels_count_not_rank(self):
        v=[(10,1),(9,1),(1,10),(1,9)];a=ordered_stats(v,[0,1,2,3],[0,0,1,1]);b=ordered_stats(v,[0,2,1,3],[0,0,1,1]);self.assertEqual((a['topic_switches'],b['topic_switches']),(1,3));self.assertEqual(a['profile_sha256'],b['profile_sha256'])

if __name__=='__main__':unittest.main()
