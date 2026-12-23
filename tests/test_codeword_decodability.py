import unittest
from src.statistics.codeword_decodability import remainder_decision,all_word_parses
from tools.E569_product_automaton_oracle import decide
class Cases(unittest.TestCase):
    def test_prefix_code(self):self.assertTrue(remainder_decision(['0','10','11'])['uniquely_decodable'])
    def test_nonprefix_unique(self):self.assertTrue(remainder_decision(['0','01','11'])['uniquely_decodable'])
    def test_ambiguous(self):self.assertFalse(remainder_decision(['0','01','1'])['uniquely_decodable'])
    def test_single_word(self):self.assertTrue(remainder_decision(['00'])['uniquely_decodable'])
    def test_remainder_cycle_terminates(self):self.assertEqual(remainder_decision(['0','01','11'])['processed_remainders'],['1'])
    def test_collision_witness(self):
        r=decide(['0','01','1']);self.assertFalse(r['uniquely_decodable']);c=r['collision'];self.assertEqual(''.join(c['left_codewords']),''.join(c['right_codewords']));self.assertNotEqual(c['left_codewords'],c['right_codewords'])
    def test_duplicate_refused(self):
        with self.assertRaises(ValueError):remainder_decision(['0','0'])
    def test_empty_refused(self):
        with self.assertRaises(ValueError):remainder_decision([''])
    def test_remainder_cap_unknown(self):
        r=remainder_decision(['0','011','111'],1);self.assertEqual(r['status'],'CENSORED');self.assertIsNone(r['uniquely_decodable'])
    def test_automaton_cap_unknown(self):self.assertEqual(decide(['0','01','1'],1)['status'],'CENSORED')
    def test_all_ambiguous_word_parses(self):self.assertEqual(all_word_parses('01',{0:'0',1:'01',2:'1'})['parses'],[[0,2],[1]])
    def test_parse_cap_not_unique(self):
        r=all_word_parses('01',{0:'0',1:'01',2:'1'},max_parses=1);self.assertEqual(r['status'],'CENSORED');self.assertFalse(r['unique_parse'])
if __name__=='__main__':unittest.main()
