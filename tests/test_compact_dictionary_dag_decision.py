import unittest,math
from src.statistics.compact_dictionary_dag_decision import CompactDictionaryDAGModel,CompactUniqueDictionaryDAGModel
from src.statistics.dictionary_dag_code_decision import _local_z3

class CompactDictionaryTests(unittest.TestCase):
    def spec(self,**changes):
        s=dict(plaintext_words=[[0],[1],[0,1]],observed_option_groups=[['a'],['ab']],unit_inventory=[0,1,2],atom_alphabet=list('abXYZ'),max_codeword_length=2,timeout_ms=1000,max_compile_seconds=5);s.update(changes);return s
    def test_static_constant_contract(self):
        z=_local_z3();self.assertTrue(z.is_false(z.BoolVal(False)));m=CompactDictionaryDAGModel(**self.spec());self.assertTrue(m.compilation()['literal_zero_and_singleton_disjunctions']);self.assertIsNotNone(m._compact_false)
    def test_positive_completion_count(self):
        r=CompactDictionaryDAGModel(**self.spec()).check([[[0],'a'],[[1],'ab']]);self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(r['witness']['full_completion_count'],28)
    def test_OR_not_AND(self):self.assertEqual(CompactDictionaryDAGModel(**self.spec(plaintext_words=[[0]],observed_option_groups=[['a','ab']])).check()['status'],'POSSIBLE')
    def test_common_key_and_push_pop(self):
        m=CompactDictionaryDAGModel(**self.spec());self.assertEqual(m.check([[[0],'a'],[[0],'ab']])['status'],'IMPOSSIBLE');self.assertEqual(m.check()['status'],'POSSIBLE')
    def test_UD_nonprefix(self):self.assertEqual(CompactUniqueDictionaryDAGModel(**self.spec()).check([[[0],'a'],[[1],'ab']])['status'],'POSSIBLE')
    def test_UD_collision(self):self.assertEqual(CompactUniqueDictionaryDAGModel(**self.spec(plaintext_words=[[0],[1],[2]],observed_option_groups=[['a'],['b'],['ab']])).check([[[0],'a'],[[1],'b'],[[2],'ab']])['status'],'IMPOSSIBLE')
    def test_original_large_domain(self):
        alphabet=[chr(0xe000+i) for i in range(242)];r=CompactDictionaryDAGModel(**self.spec(atom_alphabet=alphabet,observed_option_groups=[[alphabet[0]]],plaintext_words=[[0]])).check();self.assertEqual(r['witness']['full_completion_count'],math.perm(58805,2))
    def test_caps_and_scope(self):
        self.assertEqual(CompactDictionaryDAGModel(**self.spec(max_compile_seconds=1e-12)).check()['status'],'UNKNOWN_CENSORED')
        with self.assertRaises(ValueError):CompactUniqueDictionaryDAGModel(**self.spec(atom_alphabet=list('abX')))
