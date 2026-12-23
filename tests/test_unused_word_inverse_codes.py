import unittest
from src.statistics.unused_word_inverse_codes import infer
def run(words,raw,**options):return infer(words,raw,[0,1,2],['0','1'],**options)
ACTUAL=[[0,'0'],[1,'01'],[2,'1']]
class Cases(unittest.TestCase):
    def test_actual_key_feasible(self):self.assertIn(ACTUAL,run([[0],[1],[2],[0,2]],['0','01','1'])['keys'])
    def test_unused_word_keeps_actual(self):self.assertIn(ACTUAL,run([[0],[1],[2],[0,2],[0,0,0]],['0','01','1'])['keys'])
    def test_empty_observations_all_prior_keys(self):r=run([],[]);self.assertEqual(r['status'],'COMPLETE');self.assertEqual(len(r['keys']),120);self.assertTrue(all(p['conditional_occurrence_reading_vectors']==1 for p in r['key_profiles']))
    def test_empty_dictionary_positive_data_zero(self):r=run([],['0']);self.assertEqual(r['status'],'COMPLETE');self.assertEqual(r['keys'],[])
    def test_repeated_unit_not_independent_occurrences(self):self.assertEqual(run([[0,0]],['01'])['keys'],[])
    def test_injectivity_not_relaxed_in_final_keys(self):self.assertEqual(run([[0,1]],['00'])['keys'],[])
    def test_node_cap_not_zero(self):r=run([],[],max_nodes=1);self.assertEqual(r['status'],'CENSORED');self.assertFalse(r['model_unique_key'])
    def test_key_cap_not_unique(self):r=run([],[],max_keys=1);self.assertEqual(r['status'],'CENSORED');self.assertFalse(r['model_unique_key'])
    def test_gate_cap_not_infeasible(self):r=run([[0],[1]],['0','1'],max_gate_calls=1);self.assertEqual(r['status'],'CENSORED')
    def test_repeated_raw_occurrences_keep_choices(self):
        r=run([[0],[1],[2],[0,2]],['01','01']);i=r['keys'].index(ACTUAL);self.assertEqual(r['key_profiles'][i]['occurrence_domain_sizes'],[2,2]);self.assertEqual(r['key_profiles'][i]['conditional_occurrence_reading_vectors'],4)
    def test_literal_wordtypes_preserved(self):r=run([[0],[0],[1]],['0']);self.assertEqual(r['supplied_plaintext_word_rows'],3);self.assertEqual(r['plaintext_wordtypes'],[[0],[1]])
    def test_unknown_plain_unit_refused(self):
        with self.assertRaises(ValueError):run([[9]],['0'])
    def test_outside_atom_alphabet_refused(self):
        with self.assertRaises(ValueError):run([[0]],['2'])
    def test_capacity_zero_explicit_model(self):r=infer([],[],list(range(7)),['0','1']);self.assertEqual(r['status'],'COMPLETE');self.assertEqual(r['keys'],[])
    def test_opaque_unit_relabeling(self):
        words=[[0],[1],[2],[0,2]];raw=['0','01','1'];base=run(words,raw);labels={0:11,1:29,2:7};other=infer([[labels[u] for u in row] for row in words],raw,[11,29,7],['0','1']);inverse={v:k for k,v in labels.items()};expected={tuple(map(tuple,k)) for k in base['keys']};actual={tuple(sorted((inverse[u],v) for u,v in k)) for k in other['keys']};self.assertEqual(expected,actual)
if __name__=='__main__':unittest.main()
