import unittest
from tools.E581_known_query_manifest import package_queries
SPEC=dict(plaintext_words=[[0],[1]],observed_occurrences=['1','0','1'])
def readings():return dict(marginals=[dict(raw_type_index=0,word_index=0,result=dict(status='POSSIBLE'))],joint_vectors=[dict(word_indices=[1,0,1],result=dict(status='POSSIBLE'))])
class Cases(unittest.TestCase):
    def test_sorted_type_index_not_occurrence_index(self):self.assertEqual(package_queries(SPEC,readings(),'POSSIBLE')['queries'][1]['constraints'],[[[0],'0']])
    def test_occurrence_order_preserved(self):self.assertEqual(package_queries(SPEC,readings(),'POSSIBLE')['queries'][2]['constraints'],[[[1],'1'],[[0],'0'],[[1],'1']])
    def test_prior_answers_separate(self):self.assertTrue(all('prior_status' not in q for q in package_queries(SPEC,readings(),'POSSIBLE')['queries']))
    def test_incomplete_prior_preserved(self):
        r=readings();r['marginals'][0]['result']['status']='UNKNOWN_CENSORED';self.assertEqual(package_queries(SPEC,r,'POSSIBLE')['audit_references'][1]['prior_status'],'UNKNOWN_CENSORED')
    def test_missing_old_sequence_refused(self):
        r=readings();r['old_sequence_rechecks']=[dict(word_indices=[0],result=dict(status='POSSIBLE'))]
        with self.assertRaises(ValueError):package_queries(SPEC,r,'POSSIBLE')
    def test_old_repetition_not_new_projection(self):
        r=readings();r['old_sequence_rechecks']=[dict(word_indices=[1,0,1],result=dict(status='POSSIBLE'))];p=package_queries(SPEC,r,'POSSIBLE',old_sequence=['1','1','0']);self.assertEqual(p['queries'][-1]['constraints'],[[[1],'1'],[[0],'1'],[[1],'0']])
    def test_vector_length_mismatch_refused(self):
        r=readings();r['joint_vectors'][0]['word_indices']=[0]
        with self.assertRaises(ValueError):package_queries(SPEC,r,'POSSIBLE')
    def test_invalid_type_index_refused(self):
        r=readings();r['marginals'][0]['raw_type_index']=9
        with self.assertRaises(ValueError):package_queries(SPEC,r,'POSSIBLE')
if __name__=='__main__':unittest.main()
