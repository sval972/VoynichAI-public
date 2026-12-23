import unittest
from src.statistics.fixed_partial_word_reading import candidate_reading as f
from tools.E658_independent_word_reading import independent_candidate as g,verify_witness
U=[0,1];A=['x','y']
class Tests(unittest.TestCase):
    def test_unassigned(self):
        r=f([0,1],'xxy',U,A,[[0,'x']]);self.assertEqual(r['status'],'COMPLETE_POSSIBLE');verify_witness([0,1],'xxy',U,A,[[0,'x']],r)
    def test_repeated(self):
        self.assertEqual(f([0,0],'xy',U,A,[])['status'],'COMPLETE_IMPOSSIBLE')
    def test_owner_unused_bound(self):
        self.assertEqual(f([1],'x',U,A,[[0,'x']])['status'],'COMPLETE_IMPOSSIBLE')
    def test_no_erasure(self):
        self.assertEqual(f([0,1],'x',U,A,[])['status'],'COMPLETE_IMPOSSIBLE')
    def test_capacity_unused_units(self):
        self.assertEqual(f([0],'x',[0,1,2],['x'],[])['reason'],'GLOBAL_CAPACITY')
    def test_wrong_unique(self):
        p=[[0,'y'],[1,'x']]
        self.assertFalse(g([0],'x',U,A,p));self.assertTrue(g([1],'x',U,A,p))
    def test_visible_only_hides_candidate(self):
        p=[[0,'x']];self.assertTrue(g([0,0],'xx',U,A,p));self.assertTrue(g([1],'xx',U,A,p))
    def test_arbitrary_unused_binding_preserved(self):
        r=f([0],'x',U,A,[[1,'yy']]);self.assertIn([1,'yy'],r['bindings'])
    def test_censorship(self):
        r=f([0,1],'xy',U,A,[],max_nodes=1);self.assertEqual(r['status'],'CENSORED');self.assertIsNone(r['full_completion_count'])
    def test_capacity_completion_count(self):
        self.assertEqual(f([0],'x',U,A,[])['full_completion_count'],5)
    def test_invalid_partial(self):
        with self.assertRaises(ValueError):f([0],'x',U,A,[[0,'x'],[1,'x']])
    def test_repeat_length_not_interval(self):
        self.assertEqual(f([0,1,0,1],'xxxxx',U,A,[])['status'],'COMPLETE_IMPOSSIBLE')
if __name__=='__main__':unittest.main()

