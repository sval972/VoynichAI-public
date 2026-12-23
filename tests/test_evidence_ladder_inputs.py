import unittest
from tools.E579_evidence_ladder_inputs import evidence_inputs
WORDS=[[0,2],[0,7,5],[7,4,1],[3,1,6]]
KEY=[[u,('0'+'1'*u) if u<7 else '1'*7] for u in range(8)]
class Cases(unittest.TestCase):
    def test_three_interventions(self):self.assertEqual(len(evidence_inputs(WORDS,[('TEST',KEY)])['solver_inputs']),3)
    def test_fixed_inventory_and_domain(self):
        for s in evidence_inputs(WORDS,[('TEST',KEY)])['solver_inputs']:self.assertEqual((s['unit_inventory'],s['max_codeword_length']),(list(range(8)),7))
    def test_missing_word_retains_all_observations(self):
        a,b,c=evidence_inputs(WORDS,[('TEST',KEY)])['solver_inputs'];self.assertEqual(a['observed_occurrences'],b['observed_occurrences']);self.assertEqual(b['plaintext_words'],WORDS[1:])
    def test_impossible_atom_is_addition(self):
        a,b,c=evidence_inputs(WORDS,[('TEST',KEY)])['solver_inputs'];self.assertEqual(set(c['observed_occurrences'])-set(a['observed_occurrences']),{'0'})
    def test_four_distinct_raw_types(self):self.assertEqual(len(set(evidence_inputs(WORDS,[('TEST',KEY)])['solver_inputs'][0]['observed_occurrences'])),4)
    def test_truth_separate(self):self.assertNotIn('actual_key',evidence_inputs(WORDS,[('TEST',KEY)])['solver_inputs'][0])
    def test_incomplete_inventory_refused(self):
        with self.assertRaises(ValueError):evidence_inputs(WORDS[:3],[('TEST',KEY)])
    def test_alias_key_refused(self):
        with self.assertRaises(ValueError):evidence_inputs(WORDS,[('TEST',[[u,'0'] for u in range(8)])])
if __name__=='__main__':unittest.main()
