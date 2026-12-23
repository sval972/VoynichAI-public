import unittest
from src.statistics.proof_guided_length_search_v2 import search_length_profiles

class LoopTests(unittest.TestCase):
    def test_positive_full_key(self):
        r=search_length_profiles([0,1,2],list('abc'),[[[[0,'a']]],[[[1,'bb']]]]);self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(dict(r['witness']['full_key'])[1],'bb')
    def test_parent_negative_empty_cube(self):
        r=search_length_profiles([0,1],list('ab'),[[[[0,'a']]],[[[0,'b']]]]);self.assertEqual(r['status'],'IMPOSSIBLE');self.assertEqual(r['stop_reason'],'EMPTY_VERIFIED_ORIGINAL_FACTOR_CUBE')
    def test_relaxed_negative(self):
        r=search_length_profiles([0],list('ab'),[[[[0,'a']]],[[[0,'aa']]]]);self.assertEqual(r['status'],'IMPOSSIBLE');self.assertEqual(r['attempts'],[])
    def test_capacity_learning_then_positive(self):
        r=search_length_profiles([0,1,2],list('ab'),[]);self.assertEqual(r['status'],'POSSIBLE');self.assertTrue(r['verified_cubes']);self.assertIn(2,[len(v) for u,v in r['witness']['full_key']])
    def test_temporary_unknown_is_not_negative(self):
        g=[[[[0,'a']]],[[[1,'b']]]];r=search_length_profiles([0,1],list('ab'),g,exact_max_nodes=1);self.assertEqual(r['status'],'UNKNOWN_CENSORED');self.assertEqual(r['stop_reason'],'SCHEDULER_EXHAUSTED_WITH_UNKNOWN_BACKLOG');self.assertEqual(r['unknown_profiles'],[[1,1]]);self.assertEqual(r['verified_cubes'],[])
    def test_attempt_cap(self):
        r=search_length_profiles([0,1,2],list('ab'),[],max_profiles=1);self.assertEqual(r['status'],'UNKNOWN_CENSORED');self.assertEqual(r['stop_reason'],'PROFILE_ATTEMPT_CAP');self.assertTrue(r['verified_cubes'])
    def test_time_cap(self):self.assertEqual(search_length_profiles([0],list('ab'),[],max_seconds=1e-12)['status'],'UNKNOWN_CENSORED')
    def test_empty_original_factor(self):self.assertEqual(search_length_profiles([0],list('ab'),[[]])['status'],'IMPOSSIBLE')
    def test_L1(self):self.assertEqual(search_length_profiles([0,1],list('ab'),[],max_codeword_length=1)['status'],'POSSIBLE')
    def test_literal_original_alphabet(self):
        with self.assertRaises(ValueError):search_length_profiles([0],list('ab'),[[[[0,'z']]]])

if __name__=='__main__':unittest.main()
