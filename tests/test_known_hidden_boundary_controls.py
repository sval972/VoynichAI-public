import unittest
from tools.E574_known_hidden_builder import build
from tools.E574_independent_word_relations import word_relation,infer_relations
class Cases(unittest.TestCase):
    def test_literal_combining_selection(self):
        r=build(['!a','a\u0301b','bc','cd','de','zz'])
        self.assertEqual(r['selection'][0]['literal_word'],'a\u0301b')
        self.assertEqual(r['selection'][0]['units'],['a\u0301','b'])
    def test_repeated_occurrence_is_not_extra_type(self):
        r=build(['ab','bc','cd','de'])
        for s in r['solver_inputs']:self.assertEqual(s['observed_occurrences'][-1],s['observed_occurrences'][0])
    def test_fixed_domain_across_lexicon_growth(self):
        r=build(['ab','bc','cd','de']);a,b=r['solver_inputs'][:2]
        for field in ['unit_inventory','atom_alphabet','max_codeword_length','observed_occurrences']:self.assertEqual(a[field],b[field])
    def test_no_actual_key_in_solver_input(self):
        r=build(['ab','bc','cd','de']);self.assertTrue(all('actual_key' not in s for s in r['solver_inputs']))
    def test_relation_repeat_consistency(self):self.assertEqual(word_relation([0,0],'01',2),[])
    def test_relation_injective_consistency(self):self.assertEqual(word_relation([0,1],'00',2),[])
    def test_relation_two_segmentations(self):
        self.assertEqual(len(word_relation([0,1],'001',2)),2)
    def test_empty_and_cap_scope(self):
        self.assertEqual(infer_relations([],[],[0,1,2],['0','1'],2)['families'],[[]])
        self.assertEqual(infer_relations([[0]],['0'],[0,1,2],['0','1'],2,max_attempts=0)['status'],'CENSORED')
if __name__=='__main__':unittest.main()
