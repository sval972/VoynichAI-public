import unittest
from src.statistics.native_inverse_casepack import literal_lexicon,formal_alphabet,render_routes,known_control
class Cases(unittest.TestCase):
    def test_preserves_combining_sequence_and_precomposed_distinction(self):
        r=literal_lexicon(['é','e\u0301']);self.assertEqual(len(r['unit_symbols']),3);self.assertEqual([len(w) for w in r['plaintext_words']],[1,2])
    def test_hebrew_final_forms_distinct(self):self.assertEqual(len(literal_lexicon(['כ','ך'])['unit_symbols']),2)
    def test_duplicate_words_refused(self):
        with self.assertRaises(ValueError):literal_lexicon(['a','a'])
    def test_full_alphabet_preserved_beyond_observations(self):
        a=formal_alphabet(['Q2','A1','UNSEEN']);self.assertEqual(len(a['atom_alphabet']),3);self.assertEqual(render_routes([['A1','Q2','A1']],a),[chr(0xe000)+chr(0xe001)+chr(0xe000)])
    def test_unknown_route_label_refused(self):
        with self.assertRaises(ValueError):render_routes([['missing']],formal_alphabet(['known']))
    def test_known_mixed_teacher_injective_and_present(self):
        lex=literal_lexicon(['a','b','ab','aa']);a=formal_alphabet(['a','b','c']);spec,t=known_control(lex,['ab','aa'],a,True);self.assertEqual(spec['max_codeword_length'],2);self.assertEqual([len(s) for s in spec['observed_occurrences']],[3,4]);self.assertEqual(len(set(v for _,v in t['actual_key'])),2)
    def test_teacher_word_missing_refused(self):
        with self.assertRaises(ValueError):known_control(literal_lexicon(['a']),['b'],formal_alphabet(['a','b']))
    def test_model_inventory_full_vocabulary_not_selected_words(self):
        lex=literal_lexicon(['ab','xyz']);_,t=known_control(lex,['ab'],formal_alphabet(list('abcdef')));self.assertEqual(len(t['actual_key']),5)
    def test_direction_render_preserves_order(self):
        a=formal_alphabet(['A','B']);self.assertNotEqual(render_routes([['A','B']],a),render_routes([['B','A']],a))
if __name__=='__main__':unittest.main()
