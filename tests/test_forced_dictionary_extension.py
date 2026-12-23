import unittest
from src.statistics.forced_dictionary_extension import extend_dictionary as f
class Tests(unittest.TestCase):
    def test_force_one_unknown(self):
        r=f([[0,1]],['ab'],[0,1],['a','b'],1,[[0,'a']]);self.assertEqual(r['status'],'COMPLETE_WITNESS');self.assertEqual(r['final_bindings'],[[0,'a'],[1,'b']])
    def test_repeat_unknown(self):
        r=f([[0,0]],['abab'],[0],['a','b'],2,[]);self.assertEqual(r['final_bindings'],[[0,'ab']])
    def test_nonUD_source_reuse(self):
        r=f([[0],[1,2]],['ab'],[0,1,2],['a','b'],2,[[0,'ab'],[1,'a'],[2,'b']]);self.assertEqual(r['status'],'COMPLETE_WITNESS')
    def test_multiunknown_stall(self):
        r=f([[0,1]],['ab'],[0,1],['a','b'],1,[]);self.assertEqual(r['status'],'PROPAGATION_STALLED')
    def test_missing_word(self):
        r=f([[0]],['b'],[0,1],['a','b'],1,[[0,'a']]);self.assertEqual(r['proof']['kind'],'FULLY_KNOWN_WORD_ABSENT')
    def test_empty_resource(self):self.assertEqual(f([[0]],[],[0],['a'],1,[])['status'],'MODEL_EXCLUDED')
    def test_empty_constraints(self):self.assertEqual(f([],[],[0],['a'],1,[])['status'],'COMPLETE_WITNESS')
    def test_batch_collision(self):
        r=f([[0],[1]],['a'],[0,1],['a','b'],1,[]);self.assertEqual(r['proof']['kind'],'FORCED_OWNERSHIP_COLLISION')
    def test_intersection_empty(self):
        r=f([[0,1],[1,0]],['ab'],[0,1],['a','b'],1,[[0,'a']]);self.assertEqual(r['status'],'MODEL_EXCLUDED')
    def test_budget_censor_preserves_seed(self):
        r=f([[1]],['a','b'],[0,1],['a','b'],1,[[0,'a']],max_checks=1);self.assertEqual(r['status'],'CENSORED');self.assertEqual(r['final_bindings'],[[0,'a']]);self.assertFalse(r['rounds'][0]['committed'])
    def test_seed_preserved(self):
        r=f([[0,1]],['ab'],[0,1],['a','b'],1,[[0,'a']]);self.assertIn([0,'a'],r['final_bindings'])
    def test_capacity(self):self.assertEqual(f([],[],[0,1],['a'],1,[])['proof']['kind'],'GLOBAL_CAPACITY')
    def test_no_first_dictionary_guess(self):
        r=f([[0]],['a','b'],[0],['a','b'],1,[]);self.assertEqual(r['status'],'PROPAGATION_STALLED');self.assertEqual(r['final_bindings'],[])
if __name__=='__main__':unittest.main()

