import unittest,copy
from tools.E578_frozen_candidate_builder import build_candidate
KEY=[[u,('0'+'1'*u) if u<7 else '1'*7] for u in range(8)]
def candidate():
    words=['ab','acd','def','fgh'];return dict(max_units=3,selected_rows=[dict(index=i*10,literal_word=w,units=list(w)) for i,w in enumerate(words)],active_units=list('abcdefgh'))
class Cases(unittest.TestCase):
    def test_preserves_frozen_order_and_indices(self):self.assertEqual([r['source_occurrence_index'] for r in build_candidate(candidate(),[('TEST',KEY)])['selection']],[0,10,20,30])
    def test_exact_eight_slots(self):self.assertEqual(build_candidate(candidate(),[('TEST',KEY)])['solver_inputs'][0]['unit_inventory'],list(range(8)))
    def test_reused_codebook(self):self.assertEqual(build_candidate(candidate(),[('TEST',KEY)])['audit_truth'][0]['actual_key'],KEY)
    def test_truth_not_input(self):self.assertNotIn('actual_key',build_candidate(candidate(),[('TEST',KEY)])['solver_inputs'][0])
    def test_same_observations_across_dictionary_growth(self):
        cases=build_candidate(candidate(),[('TEST',KEY)])['solver_inputs'];self.assertEqual(cases[0]['observed_occurrences'],cases[1]['observed_occurrences'])
    def test_duplicate_word_refused(self):
        c=candidate();c['selected_rows'][3]=copy.deepcopy(c['selected_rows'][2])
        with self.assertRaises(ValueError):build_candidate(c,[('TEST',KEY)])
    def test_literal_unit_mismatch_refused(self):
        c=candidate();c['selected_rows'][1]['literal_word']='xyz'
        with self.assertRaises(ValueError):build_candidate(c,[('TEST',KEY)])
    def test_inventory_repair_refused(self):
        c=candidate();c['active_units'].append('i')
        with self.assertRaises(ValueError):build_candidate(c,[('TEST',KEY)])
if __name__=='__main__':unittest.main()
