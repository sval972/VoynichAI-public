import unittest
from src.statistics.finite_dictionary_dag import compile_dictionary,match_bound_output
class DictionaryDAGTests(unittest.TestCase):
    def test_suffixes_shared(self):
        g=compile_dictionary([[0,2],[1,2]]);self.assertLess(len(g['nodes']),g['trie_nodes']);self.assertEqual(len(g['nodes']),3)
    def test_accepting_prefix_not_lost(self):
        g=compile_dictionary([[0],[0,1]]);self.assertTrue(match_bound_output(g,'a',{0:'a',1:'b'})['matched']);self.assertTrue(match_bound_output(g,'ab',{0:'a',1:'b'})['matched']);self.assertFalse(match_bound_output(g,'abb',{0:'a',1:'b'})['matched'])
    def test_repeated_units(self):
        g=compile_dictionary([[0,0]]);self.assertTrue(match_bound_output(g,'0101',{0:'01'})['matched']);self.assertFalse(match_bound_output(g,'0110',{0:'01'})['matched'])
    def test_word_aliases_are_membership_only(self):
        g=compile_dictionary([[0,2],[1]]);r=match_bound_output(g,'01',{0:'0',1:'01',2:'1'});self.assertTrue(r['matched']);self.assertIn(r['witness_word'],[[0,2],[1]]);self.assertTrue(r['witnesses_not_exhaustive_or_unique'])
    def test_partial_negative_not_full_key_exclusion(self):
        g=compile_dictionary([[0,1]]);self.assertFalse(match_bound_output(g,'ab',{0:'a'})['matched']);self.assertTrue(match_bound_output(g,'ab',{0:'a',1:'b'})['matched'])
    def test_empty_language(self):
        g=compile_dictionary([]);self.assertFalse(match_bound_output(g,'',{})['matched']);self.assertIsNone(g['nodes'][g['root']]['min_remaining_units'])
    def test_duplicate_input_count_retained(self):
        g=compile_dictionary([[0],[0],[1]]);self.assertEqual((g['input_words'],g['distinct_unit_words'],g['duplicate_input_unit_words']),(3,2,1))
    def test_compiler_cap_not_partial_language(self):
        g=compile_dictionary([[0,1]],max_trie_nodes=2);self.assertEqual(g['status'],'CENSORED');self.assertIsNone(g['nodes'])
        with self.assertRaises(ValueError):match_bound_output(g,'ab',{0:'a',1:'b'})
    def test_matcher_cap_not_negative(self):
        r=match_bound_output(compile_dictionary([[0]]),'a',{0:'a'},max_states=1);self.assertEqual(r['status'],'CENSORED');self.assertIsNone(r['matched'])
    def test_order_and_names_preserved(self):
        g=compile_dictionary([[91,7],[42,7]]);self.assertTrue(match_bound_output(g,'xy',{91:'x',42:'z',7:'y'})['matched']);self.assertFalse(match_bound_output(g,'yx',{91:'x',42:'z',7:'y'})['matched'])
    def test_literal_unicode_and_letter_alias(self):
        g=compile_dictionary([[0],[1]]);self.assertTrue(match_bound_output(g,'\u00e9',{0:'\u00e9',1:'\u00e9'})['matched']);self.assertFalse(match_bound_output(g,'e\u0301',{0:'\u00e9',1:'\u00e9'})['matched'])
    def test_invalid_words(self):
        for words in [[[]],[[-1]],[[True]],[[0]*129]]:
            with self.assertRaises(ValueError):compile_dictionary(words)
if __name__=='__main__':unittest.main()
