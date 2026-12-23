import unittest
from src.statistics.segmented_lexical_adapter import adapt,decode_key,encoder_consistency
from tools.E376_joint_lexical_constraints import solve

class Tests(unittest.TestCase):
    def test_multicodepoint_unit(self):
        a=adapt([[0,1]],['a\u0301b'],'BASE_MARK');self.assertEqual(len(a['dictionary'][0]),2);r=solve(a['queries'],a['dictionary']);self.assertEqual(decode_key(a,r['partial_keys'][0]),[[0,'a\u0301'],[1,'b']])
    def test_occurrences_retained(self):
        a=adapt([[0,1],[0,1]],['ab'],'BASE_MARK');self.assertEqual(len(a['queries']),1);self.assertEqual(a['occurrence_query_indices'],[0,0]);self.assertEqual(a['original_encoded_rows'],[[0,1],[0,1]])
    def test_literal_unicode(self):
        a=adapt([[0]],['á','a\u0301'],'BASE_MARK');self.assertEqual(len(a['plain_bridge']),2);self.assertEqual(len(a['dictionary']),2)
    def test_empty_vocabulary(self):
        a=adapt([[0]],[],'BASE_MARK');self.assertEqual(solve(a['queries'],a['dictionary'])['partial_keys'],[])
    def test_encoder_boundary(self):
        r=encoder_consistency([[0,1]],[[0,'ab'],[1,'\u0301']],'BASE_MARK');self.assertFalse(r[0]['consistent']);self.assertEqual(r[0]['unitizer_partition'],['a','b\u0301'])
    def test_valid_boundary(self):self.assertTrue(encoder_consistency([[0,1]],[[0,'a\u0301'],[1,'b']],'BASE_MARK')[0]['consistent'])
    def test_invalid(self):
        with self.assertRaises(ValueError):adapt([[True]],['a'],'BASE_MARK')
        with self.assertRaises(ValueError):adapt([[0]],[''],'BASE_MARK')
        with self.assertRaises(ValueError):adapt([[0]],['a'],'unknown')
    def test_key_validation(self):
        a=adapt([[0,1]],['ab'],'BASE_MARK')
        with self.assertRaises(ValueError):decode_key(a,[])
        with self.assertRaises(ValueError):encoder_consistency([[0,1]],[[0,'a'],[1,'a']],'BASE_MARK')

if __name__=='__main__':unittest.main()
