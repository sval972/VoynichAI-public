import unittest
from src.statistics.directional_length_necessities import match_directional_capacity as f,collision_allowed_coverage as c
from tools.E659_independent_lengths import verify_matching,verify_coverage
class Tests(unittest.TestCase):
    def test_expansion_direction(self):
        self.assertEqual(f({1:1},{2:1},2,'PLAIN_TO_NATIVE')['maximum_matched_types'],0)
        self.assertEqual(f({1:1},{2:1},2,'NATIVE_TO_PLAIN_WITH_UD')['maximum_matched_types'],1)
    def test_collision_is_not_capacity(self):
        # Native aa and b both decode xx with distinct codes a=x,b=xx.
        self.assertEqual(c({1:1,2:1},{2:1},2)['status'],'LENGTH_COVERAGE_PASSED')
        self.assertEqual(f({1:1,2:1},{2:1},2,'NATIVE_TO_PLAIN_WITH_UD')['maximum_matched_types'],1)
    def test_capacity_not_tokens(self):
        self.assertEqual(f({1:2},{1:1},1,'PLAIN_TO_NATIVE')['maximum_matched_types'],1)
    def test_long_word_coverage(self):
        self.assertEqual(c({8:2},{7:100},4)['unsupported_target_types'],2)
    def test_empty_target(self):
        self.assertEqual(c({}, {},1)['status'],'LENGTH_COVERAGE_PASSED')
        self.assertEqual(f({}, {},1,'PLAIN_TO_NATIVE')['maximum_matched_types'],0)
    def test_empty_source(self):
        self.assertEqual(c({1:2},{},2)['unsupported_target_types'],2)
    def test_hall_all_neighbors(self):
        r=f({1:2,2:2},{1:1,2:1},2,'NATIVE_TO_PLAIN_WITH_UD');self.assertTrue(verify_matching({1:2,2:2},{1:1,2:1},2,'NATIVE_TO_PLAIN_WITH_UD',r))
    def test_reassignment(self):
        r=f({1:1,2:1},{1:1,2:1},2,'PLAIN_TO_NATIVE');self.assertEqual(r['maximum_matched_types'],2)
    def test_fixed_one_equal(self):
        a=f({1:2,2:1},{1:1,2:2},1,'PLAIN_TO_NATIVE');b=f({1:2,2:1},{1:1,2:2},1,'NATIVE_TO_PLAIN_WITH_UD');self.assertEqual(a['maximum_matched_types'],b['maximum_matched_types'])
    def test_formal_unit_length_distinct(self):
        word='ch';formal=['K1'];self.assertNotEqual(len(word),len(formal))
        self.assertEqual(f({len(formal):1},{1:1},1,'PLAIN_TO_NATIVE')['maximum_matched_types'],1)
    def test_coverage_certificate(self):
        r=c({1:1,3:2},{1:4,2:1},2);self.assertTrue(verify_coverage({1:1,3:2},{1:4,2:1},2,r))
    def test_misused_direction_rejected(self):
        with self.assertRaises(ValueError):f({1:1},{1:1},2,'NATIVE_TO_PLAIN_ALLOW_COLLISIONS')
if __name__=='__main__':unittest.main()

