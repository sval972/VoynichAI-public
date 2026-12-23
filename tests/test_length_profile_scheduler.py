import unittest,copy
from src.statistics.length_profile_scheduler import propose_length_profile
from src.statistics.finite_support_refutation_verifier import verify_refutation

class SchedulerTests(unittest.TestCase):
    def test_shared_lengths_not_shared_ownership(self):
        r=propose_length_profile([0,1],[[[[0,'a'],[1,'b']]]]);self.assertEqual(r['unit_lengths'],[1,1])
    def test_wildcard_unused(self):self.assertEqual(propose_length_profile([2,9],[[[[2,'aa']]]])['unit_lengths'],[2,1])
    def test_duplicates(self):
        r=propose_length_profile([0],[[[[0,'aa']],[[0,'bb']]]]);self.assertEqual(len(r['private_spec']['groups'][0]),1)
    def test_empty_factor(self):self.assertEqual(propose_length_profile([0],[[]])['status'],'IMPOSSIBLE')
    def test_empty_cube(self):self.assertEqual(propose_length_profile([0],[],[[]])['status'],'IMPOSSIBLE')
    def test_negated_cube_disjunction(self):
        r=propose_length_profile([0,1],[],[[[0,1],[1,1]]]);self.assertIn(2,r['unit_lengths'])
    def test_supplied_exclusions_not_key_truth(self):
        r=propose_length_profile([0],[[[[0,'a']]]],[[[0,1]]]);self.assertEqual(r['status'],'IMPOSSIBLE');self.assertTrue(r['exclusions_are_supplied_constraints_not_verified_here'])
    def test_L1(self):
        self.assertEqual(propose_length_profile([0,1],[],max_codeword_length=1)['unit_lengths'],[1,1]);self.assertEqual(propose_length_profile([0],[],[[[0,1]]],max_codeword_length=1)['status'],'IMPOSSIBLE')
    def test_malformed_cube(self):
        for bad in [[[[0,True]]],[[[0,3]]],[[[0,1],[0,1]]],[[[9,1]]]]:
            with self.assertRaises(ValueError):propose_length_profile([0],[],bad)
    def test_malformed_row(self):
        for groups in [[[[[0,'a'],[0,'b']]]],[[[[0,'a'],[1,'a']]]],[[[[0,'aaa']]]]]:
            with self.assertRaises(ValueError):propose_length_profile([0,1],groups)
    def test_group_cap(self):
        with self.assertRaises(ValueError):propose_length_profile([0],[[]]*129)
    def test_time_censor(self):self.assertEqual(propose_length_profile([0],[],max_compile_seconds=1e-12)['status'],'UNKNOWN_CENSORED')
    def test_node_censor(self):
        r=propose_length_profile([0,1],[[[[0,'a']]],[[[1,'bb']]]],max_nodes=1);self.assertEqual(r['status'],'UNKNOWN_CENSORED');self.assertIsNone(r['private_result']['refutation'])
    def test_literal_negative_proof_and_tamper(self):
        r=propose_length_profile([0],[[[[0,'a']]],[[[0,'aa']]]]);s=r['private_spec'];p=r['private_result']['refutation'];self.assertEqual(verify_refutation(**s,refutation=p)['status'],'VERIFIED');p=copy.deepcopy(p);p['predicate_sha256']='0'*64;self.assertEqual(verify_refutation(**s,refutation=p)['status'],'INVALID')

if __name__=='__main__':unittest.main()
