import unittest,itertools
from src.statistics.finite_cylinder_cover import cylinder_covered,compare_unions
U=[0,1,2];V=['0','1','00','01','10','11']
class Cases(unittest.TestCase):
    def test_empty_target_counterexample(self):self.assertEqual(cylinder_covered([],[],U,V)['status'],'NOT_COVERED')
    def test_empty_cylinder_covers(self):self.assertEqual(cylinder_covered([], [[]],U,V)['status'],'COVERED')
    def test_binding_conflict(self):self.assertEqual(cylinder_covered([[0,'0']], [[[0,'1']]],U,V)['status'],'NOT_COVERED')
    def test_union_collectively_covers(self):
        self.assertEqual(cylinder_covered([],[[[0,v]] for v in V],U,V)['status'],'COVERED')
    def test_anonymous_reservoir_not_independent_alias(self):
        q=cylinder_covered([],[[[0,'0']],[[1,'0']],[[2,'0']]],U,['0','1','2'])
        self.assertEqual(q['status'],'COVERED')
    def test_extra_anonymous_capacity_changes_answer(self):
        q=cylinder_covered([],[[[0,'0']],[[1,'0']],[[2,'0']]],U,['0','1','2','3'])
        self.assertEqual(q['status'],'NOT_COVERED')
        self.assertEqual(set(dict(q['counterexample']).values()),{'1','2','3'})
    def test_injective_capacity_empty(self):self.assertEqual(cylinder_covered([],[],U,['0','1'])['status'],'COVERED')
    def test_node_cap(self):self.assertEqual(cylinder_covered([],[[[0,'0']]],U,V,max_nodes=1)['status'],'UNKNOWN_CENSORED')
    def test_call_cap(self):self.assertEqual(compare_unions([[],[[0,'0']]],[[]],U,V,max_calls=1)['status'],'UNKNOWN_CENSORED')
    def test_equivalent_overlapping_cover(self):
        self.assertEqual(compare_unions([[]],[[[0,v]] for v in V],U,V)['status'],'EQUAL')
    def test_difference_witness(self):self.assertEqual(compare_unions([[]],[[[0,'0']]],U,V)['status'],'DIFFERENT')
    def test_invalid_alias_refused(self):
        with self.assertRaises(ValueError):cylinder_covered([[0,'0'],[1,'0']],[],U,V)
    def test_opaque_relabel(self):
        self.assertEqual(cylinder_covered([],[[[11,v]] for v in V],[11,29,7],V)['status'],'COVERED')
    def test_large_unused_inventory_symbolic(self):
        self.assertEqual(cylinder_covered([[0,'x0']],[[[0,'x0']]],list(range(64)),['x'+str(i) for i in range(128)])['nodes'],1)
if __name__=='__main__':unittest.main()
