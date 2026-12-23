import unittest
from src.statistics.lexical_junction import System,Rule,forward,inverse,apply_analysis
from tools.E727_fixed_systems import systems

class TestLexicalJunction(unittest.TestCase):
    def test_identity_ambiguity(self):self.assertEqual(inverse(systems()[0],(0,0,0))['count'],'3')
    def test_fusion(self):self.assertEqual(inverse(systems()[1],(1,))['count'],'2')
    def test_empty_input_rejected_without_terminal_delete(self):self.assertEqual(inverse(systems()[0],())['count'],'0')
    def test_terminal_delete(self):self.assertEqual(inverse(systems()[4],())['count'],'1')
    def test_prefix_empty_emission(self):
        r=apply_analysis(systems()[1],[0,0],['FUSE','OPTION']);self.assertEqual(r,((1,),((1,),())))
    def test_context_retained(self):self.assertEqual(apply_analysis(systems()[3],[0,1],['CONTEXT','OPTION'])[0],(0,0,0))
    def test_context_overlap_rejected(self):
        s=System(tuple(range(6)),[(1,2),(4,0)],[Rule('END','FINAL',(1,),(2,),(),(3,)),Rule('JOIN','JOIN',(),(0,),(1,),(5,))])
        self.assertEqual(s.weak_overlaps(),[dict(word=0,incoming='JOIN',outgoing='END')])
        with self.assertRaises(ValueError):inverse(s,(4,5,3))
        with self.assertRaises(ValueError):apply_analysis(s,[1,0],['JOIN','END'])
    def test_empty_word_rejected(self):
        with self.assertRaises(ValueError):System((0,),[()])
    def test_empty_lexicon_rejected(self):
        with self.assertRaises(ValueError):System((0,),[])
    def test_duplicate_word_rejected(self):
        with self.assertRaises(ValueError):System((0,),[(0,),(0,)])
    def test_duplicate_rule_rejected(self):
        with self.assertRaises(ValueError):System((0,),[(0,)],[Rule('X','FINAL',(),(0,)),Rule('X','FINAL',(),(0,))])
    def test_cancelling_join_rejected(self):
        with self.assertRaises(ValueError):System((0,),[(0,)],[Rule('X','JOIN',(),(0,),(0,),())])
    def test_empty_join_u_rejected(self):
        with self.assertRaises(ValueError):System((0,),[(0,)],[Rule('X','JOIN',(),(),(0,),(0,))])
    def test_empty_join_v_rejected(self):
        with self.assertRaises(ValueError):System((0,),[(0,)],[Rule('X','JOIN',(),(0,),(),(0,))])
    def test_terminal_prefix_rejected(self):
        with self.assertRaises(ValueError):System((0,),[(0,)],[Rule('X','FINAL',(),(0,),(0,),(0,))])
    def test_unknown_lexical_unit(self):
        with self.assertRaises(ValueError):System((0,),[(1,)])
    def test_unknown_rule_unit(self):
        with self.assertRaises(ValueError):System((0,),[(0,)],[Rule('X','FINAL',(),(0,),(),(1,))])
    def test_unknown_surface_unit(self):
        with self.assertRaises(ValueError):inverse(systems()[0],(2,))
    def test_bool_not_integer_unit(self):
        with self.assertRaises(ValueError):System((0,True),[(0,)])
    def test_no_solution(self):self.assertEqual(inverse(systems()[3],(1,))['count'],'0')
    def test_state_censor(self):
        r=inverse(systems()[0],(0,),max_states=1);self.assertEqual(r['status'],'CENSORED_GRAPH');self.assertIsNone(r['count'])
    def test_edge_censor(self):
        r=inverse(systems()[0],(0,),max_edges=0);self.assertEqual(r['status'],'CENSORED_GRAPH');self.assertIsNone(r['count'])
    def test_zero_state_censor(self):self.assertIsNone(inverse(systems()[0],(0,),max_states=0)['count'])
    def test_zero_witness_exact(self):
        r=inverse(systems()[0],(0,),witness_cap=0);self.assertEqual(r['count'],'1');self.assertTrue(r['witnesses_truncated'])
    def test_one_witness_ambiguous(self):
        r=inverse(systems()[0],(0,0,0),witness_cap=1);self.assertEqual(r['count'],'3');self.assertEqual(len(r['witnesses']),1)
    def test_large_count(self):
        s=System((0,),[(0,),(0,0)]);a,b=1,1
        for _ in range(100):a,b=b,a+b
        r=inverse(s,(0,)*100,witness_cap=3);self.assertEqual(r['count'],str(a));self.assertEqual(len(r['witnesses']),3);self.assertTrue(r['witnesses_truncated'])
    def test_forward_all_variants(self):self.assertEqual(forward(systems()[5],[0,1])['count'],'3')
    def test_forward_censor(self):self.assertIsNone(forward(systems()[5],[0,1],max_analyses=1)['count'])
    def test_empty_analysis_rejected(self):
        with self.assertRaises(ValueError):apply_analysis(systems()[0],[],[])
    def test_internal_terminal_rejected(self):
        with self.assertRaises(ValueError):apply_analysis(systems()[4],[0,1],['DELETE','OPTION'])
    def test_final_join_rejected(self):
        with self.assertRaises(ValueError):apply_analysis(systems()[1],[0],['FUSE'])
    def test_negative_caps(self):
        with self.assertRaises(ValueError):inverse(systems()[0],(),witness_cap=-1)

if __name__=='__main__':unittest.main()
