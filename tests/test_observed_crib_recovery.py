import unittest
from src.statistics.observed_crib_recovery import recover_observed as f,read_with_partial as r,canonical_pattern
class Tests(unittest.TestCase):
    def test_empty_not_unique_full(self):
        x=f([],[],[0,1],['a','b'],1);self.assertEqual(x['complete_full_key_count'],2);self.assertEqual(x['common_observed_bindings'],[]);self.assertEqual(x['first_map'],[])
    def test_global_capacity(self):
        x=f([[0]],['a'],[0,1],['a'],1);self.assertTrue(x['global_capacity_excluded']);self.assertEqual(x['solutions'],[])
    def test_exact_anchors(self):
        x=f([[0,1],[0]],['aba','a'],[0,1,2],['a','b'],2);self.assertEqual(x['common_observed_bindings'],[[0,'a'],[1,'ba']]);self.assertEqual(x['unobserved_units'],[2]);self.assertGreater(x['complete_full_key_count'],1)
    def test_wrong_labels(self):self.assertEqual(f([[0],[0]],['a','b'],[0,1],['a','b'],1)['solutions'],[])
    def test_solution_cap(self):
        x=f([[0]],['a'],[0],['a','b'],1,max_solutions=1);self.assertEqual(x['status'],'CENSORED');self.assertIsNone(x['common_observed_bindings'])
    def test_node_cap(self):self.assertEqual(f([[0]],['a'],[0],['a','b'],1,max_nodes=1)['status'],'CENSORED')
    def test_nonUD_alias_allowed(self):
        x=f([[0],[1,2],[1]],['ab','ab','a'],[0,1,2],['a','b'],2)
        self.assertIn([[0,'ab'],[1,'a'],[2,'b']],x['solutions'])
    def test_abstain(self):
        x=r([0,1],[[0,'a']]);self.assertEqual(x['status'],'ABSTAIN_UNASSIGNED');self.assertIsNone(x['prediction'])
    def test_unavailable_vs_empty(self):
        self.assertEqual(r([0],None)['status'],'MAP_UNAVAILABLE');self.assertEqual(r([0],[])['status'],'ABSTAIN_UNASSIGNED')
    def test_undefined(self):self.assertEqual(r(None,None,False)['status'],'TEACHER_UNDEFINED')
    def test_predict(self):self.assertEqual(r([0,0],[[0,'ab']])['prediction'],'abab')
    def test_pattern(self):self.assertEqual(canonical_pattern('ערער'),(0,1,0,1))
if __name__=='__main__':unittest.main()

