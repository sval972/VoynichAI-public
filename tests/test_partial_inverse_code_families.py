import unittest,itertools
from src.statistics.partial_inverse_code_families import infer_families
VALUES=['0','1','00','01','10','11']
def run(words,raw,**kw):return infer_families(words,raw,[0,1,2],['0','1'],**kw)
def full_keys():return [dict(zip([0,1,2],values)) for values in itertools.permutations(VALUES,3)]
def union(result):return {tuple(sorted(k.items())) for k in full_keys() if any(all(k[u]==v for u,v in r['bindings']) for r in result['families'])}
class Cases(unittest.TestCase):
    def test_empty_data_one_family_all120(self):r=run([],[]);self.assertEqual(r['status'],'COMPLETE');self.assertEqual(r['family_count'],1);self.assertEqual(r['families'][0]['bindings'],[]);self.assertEqual(len(union(r)),120)
    def test_one_family_not_unique_key(self):r=run([[0]],['0']);self.assertEqual(r['family_count'],1);self.assertEqual(len(union(r)),20);self.assertTrue(r['full_key_uniqueness_not_inferred_from_family_count'])
    def test_empty_dictionary_zero(self):self.assertEqual(run([],['0'])['families'],[])
    def test_unknown_repeated_unit_exact(self):self.assertEqual(run([[0,0]],['01'])['families'],[])
    def test_injectivity_exact(self):self.assertEqual(run([[0,1]],['00'])['families'],[])
    def test_overlap_union_not_sum(self):
        r=run([[0],[1],[2],[0,2]],['01']);self.assertEqual(len(union(r)),63);self.assertEqual(sum(f['full_injective_completion_count'] for f in r['families']),64)
    def test_witnesses_do_not_exhaust_extension_readings(self):
        r=run([[0],[1],[2],[0,2]],['0','01','1']);f=[f for f in r['families'] if f['bindings']==[[0,'0'],[2,'1']]][0];vocab=r['plaintext_wordtypes'];certain=[vocab[i] for i in f['certain_lexical_witness_indices'][r['observed_wordtypes'].index('01')]];self.assertEqual(certain,[[0,2]]);self.assertTrue(f['witnesses_not_exhaustive_reading_domains'])
    def test_state_cap_censored(self):self.assertEqual(run([[0]],['0'],max_states=1)['status'],'CENSORED')
    def test_local_cap_censored(self):self.assertEqual(run([[0]],['0'],max_local_nodes=1)['status'],'CENSORED')
    def test_family_cap_censored(self):self.assertEqual(run([],[],max_families=1)['status'],'CENSORED')
    def test_unused_word_same_union(self):a=run([[0],[1],[2],[0,2]],['0','01','1']);b=run([[0],[1],[2],[0,2],[0,0,0]],['0','01','1']);self.assertEqual(union(a),union(b))
    def test_literal_inventory_refusal(self):
        with self.assertRaises(ValueError):run([[9]],['0'])
if __name__=='__main__':unittest.main()
