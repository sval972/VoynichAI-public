import unittest
from src.statistics.bounded_lexical_omissions import extend_with_omissions as f
from tools.E665_independent_omission_trace import verify_omission_trace as v
class Tests(unittest.TestCase):
    def test_strict_singleton(self):
        r=f([[0]],['a'],[0],['a','b'],1,[],0);self.assertEqual(r['final_bindings'],[[0,'a']]);self.assertEqual(r['status'],'COMPLETE_WITNESS')
    def test_OTHER_blocks_union_singleton(self):
        r=f([[0]],['a'],[0],['a','b'],1,[],1);self.assertEqual(r['final_bindings'],[]);self.assertTrue(r['rounds'][0]['unit_groups'][0]['OTHER']['allowed'])
    def test_OTHER_singleton_not_padded(self):
        r=f([[1]],[],[0,1],['a','b'],1,[[0,'a']],1);self.assertEqual(r['status'],'PROPAGATION_STALLED');self.assertEqual(r['final_bindings'],[[0,'a']])
    def test_known_miss_budget(self):
        r=f([[0],[1]],['b'],[0,1],['a','b'],1,[[0,'a']],1);self.assertEqual(r['status'],'COMPLETE_WITNESS');self.assertEqual(r['final_bindings'],[[0,'a'],[1,'b']])
    def test_global_omission_bound(self):
        r=f([[0],[1],[1,1],[2]],['b'],[0,1,2],['a','b'],2,[[0,'a']],1);self.assertEqual(r['proof']['kind'],'GLOBAL_OMISSION_LOWER_BOUND')
    def test_ownership_collision(self):
        r=f([[0],[1]],['a'],[0,1],['a','b'],1,[],0);self.assertEqual(r['proof']['kind'],'FORCED_OWNERSHIP_COLLISION')
    def test_capacity_not_fixed_by_omissions(self):self.assertEqual(f([],[],[0,1],['a'],1,[],100)['proof']['kind'],'GLOBAL_CAPACITY')
    def test_duplicate_native_occurrence_one_constraint(self):
        r=f([[0],[0]],[],[0],['a'],1,[],1);self.assertEqual(len(r['native_word_types']),1);self.assertNotEqual(r['status'],'MODEL_EXCLUDED')
    def test_alias_types_count_separately(self):
        r=f([[0],[1,1]],[],[0,1],['a','b'],2,[[0,'aa'],[1,'a']],1);self.assertEqual(r['status'],'MODEL_EXCLUDED')
        self.assertEqual(f([[0],[1,1]],[],[0,1],['a','b'],2,[[0,'aa'],[1,'a']],2)['status'],'COMPLETE_WITNESS')
    def test_nonUD_source_reuse(self):
        self.assertEqual(f([[0],[1,2]],['ab'],[0,1,2],['a','b'],2,[[0,'ab'],[1,'a'],[2,'b']],0)['status'],'COMPLETE_WITNESS')
    def test_long_repeated_code(self):
        r=f([[0,0]],['abbbabbb'],[0,1],['a','b'],4,[],0);self.assertEqual(dict(r['final_bindings'])[0],'abbb');v([[0,0]],['abbbabbb'],[0,1],['a','b'],4,[],0,r)
    def test_censor(self):
        r=f([[0]],['a','b'],[0],['a','b'],1,[],0,max_checks=1);self.assertEqual(r['status'],'CENSORED');self.assertEqual(r['final_bindings'],[]);v([[0]],['a','b'],[0],['a','b'],1,[],0,r)
    def test_empty_constraints(self):self.assertEqual(f([],[],[0],['a'],1,[],0)['status'],'COMPLETE_WITNESS')
    def test_more_budget_does_not_invent_force(self):
        r=f([[0]],['a'],[0],['a','b'],1,[],1);self.assertEqual(r['status'],'PROPAGATION_STALLED')
if __name__=='__main__':unittest.main()

