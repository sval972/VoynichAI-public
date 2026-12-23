import unittest,json
from src.statistics.segmented_lexical_adapter import adapt,decode_key
from src.statistics.lexical_surrogate_relabel import relabel
from tools.E376_joint_lexical_constraints import solve

class Tests(unittest.TestCase):
    def test_solution_invariance(self):
        a=adapt([[8,2],[2,8]],['a\u0301b','ba\u0301','ab','ba'],'BASE_MARK');expected={tuple(map(tuple,decode_key(a,k))) for k in solve(a['queries'],a['dictionary'])['partial_keys']}
        for seed in [0,1,2]:
            b=relabel(a,seed);self.assertEqual({tuple(map(tuple,decode_key(b,k))) for k in solve(b['queries'],b['dictionary'])['partial_keys']},expected)
    def test_immutability(self):
        a=adapt([[0],[0]],['a','b'],'BASE_MARK');before=json.dumps(a,sort_keys=True);relabel(a,0);self.assertEqual(json.dumps(a,sort_keys=True),before)
    def test_occurrences(self):
        a=adapt([[0],[0]],['a'],'BASE_MARK');b=relabel(a,1);self.assertEqual(b['occurrence_query_indices'],[0,0]);self.assertEqual(b['original_encoded_rows'],a['original_encoded_rows'])
    def test_bijective_labels(self):
        b=relabel(adapt([[0,1]],['ab','ba'],'BASE_MARK'),2);self.assertEqual(len({p for _,p in b['cipher_bridge']}),2);self.assertEqual(len({p for _,p in b['plain_bridge']}),2)
    def test_repeatability(self):
        a=adapt([[0]],['a','b'],'BASE_MARK');self.assertEqual(relabel(a,7),relabel(a,7))
    def test_invalid(self):
        for seed in [True,-1,'0']:
            with self.assertRaises(ValueError):relabel(adapt([[0]],['a'],'BASE_MARK'),seed)

if __name__=='__main__':unittest.main()
