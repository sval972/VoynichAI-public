import unittest
from tools.E386_sequence_graph import solve
class SequenceGraphFixtures(unittest.TestCase):
    def test_unique(self):self.assertEqual(solve(2,[(0,1,'a'),(1,2,'b')])['accepted_sequence'],['a','b'])
    def test_no_path(self):self.assertEqual(solve(2,[(0,1,'a')])['reason'],'NO_PATH')
    def test_parallel_alias(self):self.assertEqual(solve(1,[(0,1,'a'),(0,1,'alias')])['reason'],'SEQUENCE_AMBIGUITY')
    def test_partition_ambiguity(self):self.assertEqual(solve(2,[(0,1,None),(1,2,'a'),(0,2,'a')])['reason'],'PARTITION_AMBIGUITY')
    def test_blank(self):
        for n,e in [(0,[]),(1,[(0,1,None)])]:self.assertEqual(solve(n,e)['reason'],'BLANK')
    def test_repeat_order(self):self.assertEqual(solve(3,[(0,1,'b'),(1,2,'a'),(2,3,'a')])['accepted_sequence'],['b','a','a'])
    def test_censored_unique_prefix(self):
        r=solve(1,[(0,1,'a'),(0,1,'b')],1);self.assertEqual(r['exact_route_count'],2);self.assertTrue(r['refused']);self.assertFalse(r['retained_sequences_exhaustive'])
    def test_zero_cap(self):
        self.assertEqual(solve(1,[],0)['reason'],'NO_PATH');self.assertEqual(solve(0,[],0)['reason'],'CENSORED')
    def test_exact_cap_complete(self):self.assertEqual(solve(1,[(0,1,'a')],1)['reason'],'UNIQUE_ROUTE')
    def test_deterministic(self):
        e=[(0,1,'b'),(0,1,None),(0,1,'a')];self.assertEqual(solve(1,e),solve(1,list(reversed(e))))
    def test_large_exact(self):
        e=[(i,i+1,s) for i in range(100) for s in ('a','b')];r=solve(100,e,3);self.assertEqual(r['exact_route_count'],2**100);self.assertEqual(len(r['retained_routes']),3);self.assertTrue(r['refused'])
    def test_invalid_nodes_caps(self):
        for n,c in [(-1,1),(True,1),(1,-1),(1,True),(1,1.)]:
            with self.assertRaises(ValueError):solve(n,[],c)
    def test_invalid_edges(self):
        for e in [[(0,0,'a')],[(1,0,'a')],[(0,2,'a')],[(0,1,'')],[(0,1,1)],[(False,1,'a')],[(0,1,'a'),(0,1,'a')],[(0,1)]]:
            with self.assertRaises(ValueError):solve(1,e)
    def test_unreachable_edges_retained(self):
        r=solve(3,[(0,3,'a'),(1,2,'b')]);self.assertEqual(len(r['ordered_edges']),2);self.assertEqual(r['accepted_sequence'],['a'])
