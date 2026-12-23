import unittest
from copy import deepcopy
from src.statistics.word_power_necessities import word_power as p,power_eligible as e,match_word_feature_capacity as m,collision_allowed_power_coverage as c
from tools.E660_independent_powers import verify_feature_matching,verify_feature_coverage
class Tests(unittest.TestCase):
    def test_primitive(self):self.assertEqual(p('abac')['maximal_exponent'],1)
    def test_power(self):
        r=p('ababab');self.assertEqual((r['primitive_root'],r['maximal_exponent']),(['a','b'],3))
    def test_formal_ids_one_unit(self):self.assertEqual(p(['K1','K1'])['length'],2)
    def test_literal_unicode(self):self.assertEqual(p('ערער')['maximal_exponent'],2)
    def test_extra_power_under_UD(self):
        raw='aba'+'bab';self.assertEqual(p(raw)['maximal_exponent'],3)
        self.assertTrue(e((2,1),(6,3),4,'NATIVE_TO_PLAIN_WITH_UD'))
    def test_divides_not_equal(self):
        self.assertTrue(e((4,2),(8,4),2,'NATIVE_TO_PLAIN_WITH_UD'))
        self.assertFalse(e((4,2),(6,3),2,'NATIVE_TO_PLAIN_WITH_UD'))
    def test_encoder_divisibility(self):
        self.assertTrue(e((4,2),(2,1),2,'PLAIN_TO_NATIVE'));self.assertFalse(e((2,1),(2,2),2,'PLAIN_TO_NATIVE'))
    def test_collision_reuse(self):
        self.assertEqual(c({(1,1):1,(2,2):1},{(2,2):1},2)['status'],'FEATURE_COVERAGE_PASSED')
        self.assertEqual(m({(1,1):1,(2,2):1},{(2,2):1},2,'NATIVE_TO_PLAIN_WITH_UD')['maximum_matched_types'],1)
    def test_empty_source(self):self.assertEqual(c({(2,2):2},{},2)['unsupported_target_types'],2)
    def test_empty_target(self):self.assertEqual(m({},{},2)['maximum_matched_types'],0)
    def test_invalid_feature(self):
        with self.assertRaises(ValueError):m({(3,2):1},{(1,1):1},2)
    def test_hall_neighbor_omission(self):
        th={(2,1):3};sh={(2,1):1,(2,2):1};r=m(th,sh,2,'NATIVE_TO_PLAIN_WITH_UD');self.assertTrue(verify_feature_matching(th,sh,2,'NATIVE_TO_PLAIN_WITH_UD',r))
        bad=deepcopy(r);bad['hall_certificate']['source_neighbor_features'].pop()
        with self.assertRaises(AssertionError):verify_feature_matching(th,sh,2,'NATIVE_TO_PLAIN_WITH_UD',bad)
    def test_coverage_certificate(self):
        th={(2,2):1};sh={(2,1):1};r=c(th,sh,2);self.assertTrue(verify_feature_coverage(th,sh,2,r))
if __name__=='__main__':unittest.main()

