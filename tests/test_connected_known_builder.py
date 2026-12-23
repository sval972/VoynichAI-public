import unittest
from tools.E576_connected_known_builder import build_connected
KEY=[[u,('0'+'1'*u) if u<7 else '1'*7] for u in range(8)]
class Cases(unittest.TestCase):
    def test_first_seed_and_earliest_overlap(self):
        r=build_connected(['ab','xy','bc','cd','de'],[('TEST',KEY)])
        self.assertEqual([x['literal_word'] for x in r['selection']],['ab','bc','cd','de'])
    def test_can_revisit_earlier_eligible_candidate(self):
        r=build_connected(['ab','cd','bc','de'],[('TEST',KEY)])
        self.assertEqual([x['literal_word'] for x in r['selection']],['ab','bc','cd','de'])
    def test_no_replacement_seed(self):
        with self.assertRaises(ValueError):build_connected(['ab','xy','yz','zx','xz'],[('TEST',KEY)])
    def test_preserves_combining_marks(self):
        r=build_connected(['a\u0301b','bc','cd','de'],[('TEST',KEY)])
        self.assertIn('a\u0301',r['unit_labels'])
    def test_inventory_and_domain_fixed(self):
        r=build_connected(['ab','bc','cd','de'],[('TEST',KEY)])
        self.assertEqual(r['synthetic_unused_slots'],[5,6,7])
        for s in r['solver_inputs']:self.assertEqual((s['unit_inventory'],s['max_codeword_length']),(list(range(8)),7))
    def test_truth_separate(self):
        r=build_connected(['ab','bc','cd','de'],[('TEST',KEY)])
        self.assertTrue(all('actual_key' not in s for s in r['solver_inputs']))
    def test_repeated_letter_word_allowed(self):
        r=build_connected(['aa','ab','bb','bc'],[('TEST',KEY)])
        self.assertEqual(r['unit_words'][0],[0,0])
    def test_invalid_codebook_refused(self):
        with self.assertRaises(ValueError):build_connected(['ab','bc','cd','de'],[('TEST',[[0,'0']])])
if __name__=='__main__':unittest.main()
