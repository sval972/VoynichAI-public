import unittest
from src.statistics.partial_key_agreement import agreement_extension as extend
class AgreementTests(unittest.TestCase):
    def test_blank_can_complete_correctly(self):self.assertEqual(extend([0,1],['a','b'],[[0,'a']],[[0,'a'],[1,'b']],[0,1])['full_key'],[[0,'a'],[1,'b']])
    def test_bound_wrong_value_conflicts(self):self.assertEqual(extend([0,1],['a','b'],[[0,'b']],[[0,'a'],[1,'b']],[0])['reason'],'UNIT_DISAGREEMENT')
    def test_unrequested_owner_conflicts(self):self.assertEqual(extend([0,1],['a','b'],[[1,'a']],[[0,'a'],[1,'b']],[0])['reason'],'CODEWORD_OWNERSHIP_CONFLICT')
    def test_empty_agreement_is_full_original_domain(self):self.assertEqual(extend([0,1],['a','b'],[],[[0,'a'],[1,'b']],[])['completion_count'],30)
    def test_singleton_bound_has_five_completions(self):self.assertEqual(extend([0,1],['a','b'],[[0,'aa']],[[0,'a'],[1,'b']],[])['completion_count'],5)
    def test_double_codes_used_if_unary_exhausted(self):self.assertEqual(extend([0,1],['a'],[],[[0,'a'],[1,'aa']],[])['full_key'],[[0,'a'],[1,'aa']])
    def test_noninjective_partial_rejected(self):
        with self.assertRaises(ValueError):extend([0,1],['a','b'],[[0,'a'],[1,'a']],[[0,'a'],[1,'b']],[])
    def test_incomplete_teacher_rejected(self):
        with self.assertRaises(ValueError):extend([0,1],['a','b'],[],[[0,'a']],[])
    def test_duplicate_request_rejected(self):
        with self.assertRaises(ValueError):extend([0,1],['a','b'],[],[[0,'a'],[1,'b']],[0,0])
    def test_matching_observed_not_matching_unobserved_teacher(self):
        r=extend([0,1],['a','b'],[[1,'aa']],[[0,'a'],[1,'b']],[0]);self.assertEqual(r['status'],'AGREEMENT_EXTENSION_EXISTS');self.assertEqual(r['full_key'],[[0,'a'],[1,'aa']])
