import unittest
from tools.E387_interval_reader import canonical,compose,Evaluator
from tools.E374_template_shapes import normalize
class IntervalFixtures(unittest.TestCase):
    def test_canonical(self):self.assertEqual(canonical([(5,9),(7,10)]),(((0,0),(2,1)),[5,9],[3,2]))
    def test_empty(self):self.assertEqual(canonical([]),((),[0,0],[0,0]))
    def test_invalid(self):
        for p in [[(0,0),(0,0)],[(0.,1)]]:
            with self.assertRaises(ValueError):canonical(p)
    def test_composition(self):
        p,places=compose([[(3,4),(4,4)],[(7,8)]],2);self.assertEqual(p,[(0,0),(1,0),(4,0)]);self.assertEqual([r['span'] for r in places],[[0,2],[4,5]])
    def test_invalid_parts(self):
        for p,g in [([[]],0),([[(0,0)]],-1),([[(0,0)]],True)]:
            with self.assertRaises(ValueError):compose(p,g)
    def test_all_spans(self):
        e=Evaluator({'a':normalize([(0,0)],32),'b':normalize([(0,0),(1,0)],32)});r=e.read([(0,0),(2,0),(3,1)]);self.assertEqual([(a,b) for a,b,s in r['intervals']],[(0,1),(0,3),(0,4),(2,3),(2,4),(3,4)])
        self.assertIn([1,2,None],r['graph']['ordered_edges'])
    def test_alias_and_blank(self):
        t=normalize([(0,0)],32);e=Evaluator({'a':t,'alias':t});self.assertEqual(e.read([(0,0)])['graph']['reason'],'NO_PATH');self.assertEqual(e.read([])['graph']['reason'],'BLANK')
    def test_translation_and_cache_key(self):
        t={'a':normalize([(0,0)],32),'b':normalize([(0,0),(1,0)],32)};e=Evaluator(t);r=e.read([(0,0)]);s=e.read([(8,9)]);self.assertEqual(r['intervals'],s['intervals']);self.assertEqual(r['graph'],s['graph']);self.assertEqual(len(e.patterns),1)
    def test_independent_overlap_all_small(self):
        from tools.E387_independent_interval_oracle import normalized_bits
        for bits in range(4096):
            p=[(i%4,i//4) for i in range(12) if bits>>i&1]
            for g in (3,5):self.assertEqual(normalized_bits(p,g),sum(1<<b for b in normalize(p,g)))
    def test_independent_graph_all_small(self):
        from itertools import product
        from tools.E387_independent_interval_oracle import graph_oracle
        from tools.E386_sequence_graph import solve
        for s in product(('absent',None,'a','b'),repeat=3):
            es=[(a,b,k) for (a,b),k in zip([(0,1),(0,2),(1,2)],s) if k!='absent']
            for cap in (0,1,10):self.assertEqual(graph_oracle(2,es,cap),solve(2,es,cap))
