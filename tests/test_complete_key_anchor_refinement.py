import unittest
from src.statistics.complete_key_anchor_refinement import refine

class AnchorTests(unittest.TestCase):
    def setUp(self):
        self.keys=[[[0,'a'],[1,'b']],[[0,'x'],[1,'b']],[[0,'a'],[1,'y']]]
        self.queries=[dict(source_word_index=2,encoded=[0],truth='a'),
                      dict(source_word_index=3,encoded=[1],truth='b')]
    def test_correct_refines(self):
        self.assertEqual(refine(self.keys,self.queries)['remaining_key_indices'],[0])
    def test_false_precise(self):
        r=refine(self.keys,self.queries,wrong_first=True)
        self.assertEqual(r['remaining_key_indices'],[1])
        self.assertEqual(r['stop_reason'],'UNIQUE_MODEL_KEY')
    def test_unseen_abstains(self):
        self.assertEqual(refine(self.keys,[dict(source_word_index=1,encoded=[2],truth='z')])['stop_reason'],
                         'NO_DISCRIMINATING_COVERED_QUERY')
    def test_truth_not_query_selector(self):
        other=[dict(q,truth='deliberately wrong') for q in self.queries]
        self.assertEqual(refine(self.keys,other)['steps'][0]['source_word_index'],
                         refine(self.keys,self.queries)['steps'][0]['source_word_index'])
    def test_cap(self):
        r=refine(self.keys,self.queries,max_anchors=0)
        self.assertEqual(r['remaining_keys'],3);self.assertEqual(r['stop_reason'],'ANCHOR_CAP')
    def test_tie_source_order(self):
        self.assertEqual(refine(self.keys,list(reversed(self.queries)))['steps'][0]['source_word_index'],2)
    def test_duplicate_indices(self):
        with self.assertRaises(ValueError):refine(self.keys,self.queries*2)
    def test_initial_unique(self):
        self.assertEqual(refine([self.keys[0]],self.queries)['steps'],[])
    def test_nondiscriminating_key_alias(self):
        r=refine([[[0,'a'],[1,'b']],[[0,'a'],[1,'c']]],
                 [dict(source_word_index=3,encoded=[0],truth='a')])
        self.assertEqual(r['remaining_keys'],2)
    def test_missing_answer(self):
        queries=[dict(source_word_index=1,encoded=[0],truth='not in model')]
        self.assertEqual(refine(self.keys,queries)['stop_reason'],'NO_MODEL_KEY')

if __name__=='__main__':unittest.main()
