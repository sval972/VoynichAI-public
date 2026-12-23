import unittest,copy,collections
from src.statistics.length_capacity_matching import match_length_capacity as match
from tools.E655_independent_capacity import verify_capacity
class CapacityTests(unittest.TestCase):
    def check(self,t,s,L=2):r=match(t,s,L);verify_capacity(t,s,L,r);return r
    def test_empty_sides(self):self.assertEqual(self.check({}, {})['maximum_matched_types'],0)
    def test_empty_source(self):self.assertEqual(self.check({3:2},{})['hall_certificate']['deficit'],2)
    def test_equal_totals_wrong_lengths(self):self.assertEqual(self.check({1:2},{3:2})['status'],'LENGTH_RELAXATION_EXCLUDED')
    def test_shared_capacity_not_duplicated(self):self.assertEqual(self.check({2:2,3:2},{2:3})['maximum_matched_types'],3)
    def test_reassignment_needed(self):self.assertEqual(self.check({2:1,3:1},{1:1,2:1})['maximum_matched_types'],2)
    def test_duplicate_word_tokens_supply_one_type(self):
        words=['aa','aa','aa'];h=dict(collections.Counter(map(len,set(words))));self.assertEqual(self.check({2:2},h)['maximum_matched_types'],1)
    def test_known_constructed_encoder_passes(self):
        words=['a','b','aa','ab'];key={'a':'x','b':'yz'};raws={''.join(key[c] for c in w) for w in words};self.assertEqual(self.check(dict(collections.Counter(map(len,raws))),dict(collections.Counter(map(len,words))))['status'],'LENGTH_RELAXATION_FEASIBLE')
    def test_interval_fit_not_constant_code(self):
        # ABAB has length2len(A)+2len(B), always even, not5.
        self.assertEqual(self.check({5:1},{4:1})['status'],'LENGTH_RELAXATION_FEASIBLE')
    def test_omitted_hall_neighbor_rejected(self):
        t={2:3};s={1:1,2:1};r=self.check(t,s);r['hall_certificate']['source_neighbor_lengths']=[]
        with self.assertRaises(AssertionError):verify_capacity(t,s,2,r)
    def test_exceeded_assignment_rejected(self):
        r=self.check({2:1},{1:1});r['length_bin_assignment'][0][2]=2
        with self.assertRaises(AssertionError):verify_capacity({2:1},{1:1},2,r)
    def test_reversal_same_lengths(self):
        words=['ab','aaa'];forward=dict(collections.Counter(map(len,words)));backward=dict(collections.Counter(len(w[::-1]) for w in words))
        self.assertEqual(self.check({2:1,3:1},forward),self.check({2:1,3:1},backward))
    def test_large_counts_exact(self):self.assertEqual(self.check({2:100000},{1:100000})['maximum_matched_types'],100000)
