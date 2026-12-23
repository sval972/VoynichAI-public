import unittest
from src.statistics.length_two_unique_code import decide_length_two
from src.statistics.unique_dictionary_dag_decision import UniqueDictionaryDAGModel

class UniqueDictionaryTests(unittest.TestCase):
    def spec(self,**changes):
        s=dict(plaintext_words=[[0],[1],[0,1]],observed_option_groups=[['a'],['ab']],unit_inventory=[0,1,2],atom_alphabet=list('abXYZ'),max_codeword_length=2,timeout_ms=1000,max_compile_seconds=5);s.update(changes);return s
    def test_nonprefix_can_be_UD(self):self.assertTrue(decide_length_two(['a','ab'])['uniquely_decodable'])
    def test_single_edge_collision(self):self.assertFalse(decide_length_two(['a','b','ab'])['uniquely_decodable'])
    def test_longer_path_collision(self):
        d=decide_length_two(['a','ab','bc','ca']);self.assertFalse(d['uniquely_decodable']);self.assertEqual(''.join(d['collision']['left_codewords']),''.join(d['collision']['right_codewords']))
    def test_disconnected_cycle_allowed(self):self.assertTrue(decide_length_two(['a','bb'])['uniquely_decodable'])
    def test_empty_uniform_and_unicode(self):
        for words in [[],['a','b'],['ab','ba','aa'],['א','אב']]:self.assertTrue(decide_length_two(words)['uniquely_decodable'])
    def test_invalid_and_scope_refusals(self):
        for words in [['a','a'],[''],['abc']]:
            with self.assertRaises(ValueError):decide_length_two(words)
        with self.assertRaises(ValueError):UniqueDictionaryDAGModel(**self.spec(atom_alphabet=list('abX')))
        with self.assertRaises(ValueError):UniqueDictionaryDAGModel(**self.spec(max_codeword_length=3))
    def test_positive_fresh_family_and_base_restoration(self):
        m=UniqueDictionaryDAGModel(**self.spec());r=m.check([[[0],'a'],[[1],'ab']]);self.assertEqual(r['status'],'POSSIBLE');self.assertTrue(r['witness']['formal_UD_partial_key']);self.assertEqual(r['witness']['fresh_singleton_UD_completion_lower_bound'],3);self.assertEqual(m.check()['status'],'POSSIBLE')
    def test_forced_collision_rejected(self):
        m=UniqueDictionaryDAGModel(**self.spec(plaintext_words=[[0],[1],[2]],observed_option_groups=[['a'],['b'],['ab']]));self.assertEqual(m.check([[[0],'a'],[[1],'b'],[[2],'ab']])['status'],'IMPOSSIBLE')
    def test_OR_not_AND_and_unused_units(self):
        m=UniqueDictionaryDAGModel(**self.spec(plaintext_words=[[0]],observed_option_groups=[['a','ab']]));r=m.check();self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(len(r['witness']['bindings']),1);self.assertEqual(r['witness']['fresh_singleton_UD_completion_lower_bound'],6)
    def test_caps_and_empty_dictionary(self):
        self.assertEqual(UniqueDictionaryDAGModel(**self.spec(max_compile_seconds=1e-12)).check()['status'],'UNKNOWN_CENSORED');self.assertEqual(UniqueDictionaryDAGModel(**self.spec(plaintext_words=[])).check()['status'],'IMPOSSIBLE')
