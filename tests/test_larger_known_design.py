import unittest
from tools.E585_larger_known_design import build,suffix_codebook_32
def rows(n=16):return [dict(index=i,literal_word=chr(65+i)+chr(66+i),units=[chr(65+i),chr(66+i)],letter_leading=True) for i in range(n)]
class Cases(unittest.TestCase):
    def test_suffix_prefix_construction(self):
        values=suffix_codebook_32();self.assertEqual(len(set(values)),32);self.assertLessEqual(max(map(len,values)),8);self.assertTrue(all(not b.endswith(a) for a in values for b in values if a!=b))
    def test_exact_six_genuine_and_two_negative(self):r=build(rows(),'AB');self.assertEqual(len(r['models']),8);self.assertEqual(sum(not m['is_negative'] for m in r['models']),6)
    def test_constant_dictionary_inventory_domain(self):
        r=build(rows(),'AB');self.assertTrue(all(m['plaintext_words']==r['unit_words'] and m['unit_inventory']==list(range(32)) and m['max_codeword_length']==8 for m in r['models']))
    def test_nested_evidence(self):
        r=build(rows(),'AB')
        for encoder in ['SUFFIX','AMBIGUOUS']:
            stages=[m for m in r['models'] if m['encoder']==encoder and not m['is_negative']];self.assertTrue(set(stages[0]['observed_occurrences'])<=set(stages[1]['observed_occurrences'])<=set(stages[2]['observed_occurrences']))
    def test_source_prefix_not_reselected(self):self.assertEqual([r['index'] for r in build(rows(),'AB',[0,1,2,3])['selection'][:4]],[0,1,2,3])
    def test_prefix_mismatch_refused(self):
        with self.assertRaises(ValueError):build(rows(),'AB',[0,2,1,3])
    def test_incomplete_component_no_fallback(self):
        with self.assertRaises(ValueError):build(rows(4),'AB')
    def test_query_identity_and_bound(self):r=build(rows(),'AB');self.assertEqual([q['query_id'] for q in r['queries']],list(range(len(r['queries']))));self.assertLessEqual(len(r['queries']),1928)
    def test_repeated_pair_keeps_independent_word_choices(self):
        r=build(rows(),'AB');pair=next(q for q in r['queries'] if q['kind']=='REPEATED_TYPE' and q['indices']==[0,1]);self.assertEqual(pair['constraints'][0][1],pair['constraints'][1][1]);self.assertNotEqual(pair['constraints'][0][0],pair['constraints'][1][0])
    def test_truth_not_solver_models(self):self.assertTrue(all('actual_key' not in m for m in build(rows(),'AB')['models']))
if __name__=='__main__':unittest.main()
