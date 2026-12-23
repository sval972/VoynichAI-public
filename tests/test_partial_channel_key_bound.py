import unittest
from fractions import Fraction as F
from itertools import permutations,product
from src.statistics.partial_channel_key_bound import PartialChannelKeyBound,pattern
from tests.test_compiled_channel_key import make

class PartialBound(unittest.TestCase):
    def test_pattern(self):self.assertEqual(pattern((2,0,2)),((0,1,0),(2,0)))
    def test_root_envelope(self):
        g=make();b=PartialChannelKeyBound(g).evaluate([None]*3)
        for k in permutations(range(3)):
            for o in ('total_mass','best_path_product'):self.assertGreaterEqual(b[o],g.evaluate(k)[o])
    def test_full_exact(self):
        g=make();b=PartialChannelKeyBound(g)
        for k in permutations(range(3)):
            for o in ('total_mass','best_path_product'):self.assertEqual(b.evaluate(k)[o],g.evaluate(k)[o])
    def test_all_partial_envelopes(self):
        g=make();b=PartialChannelKeyBound(g)
        for p in product((None,0,1,2),repeat=3):
            v=[x for x in p if x is not None]
            if len(v)!=len(set(v)):continue
            for k in permutations(range(3)):
                if all(x is None or x==y for x,y in zip(p,k)):
                    for o in ('total_mass','best_path_product'):self.assertGreaterEqual(b.evaluate(p)[o],g.evaluate(k)[o])
    def test_refinement_monotone(self):
        b=PartialChannelKeyBound(make());root=b.evaluate([None]*3)
        for i in range(3):
            for j in range(3):
                p=[None]*3;p[i]=j
                for o in ('total_mass','best_path_product'):self.assertLessEqual(b.evaluate(p)[o],root[o])
    def test_repeated_role(self):
        b=PartialChannelKeyBound(make());self.assertEqual(b.factor((0,0),[None]*3),max(b.graph.weights[i,i] for i in range(3)))
    def test_distinct_roles(self):
        b=PartialChannelKeyBound(make());self.assertEqual(b.factor((0,1),[None]*3),max(b.graph.weights[i,j] for i in range(3) for j in range(3) if i!=j))
    def test_outside_assignments_ignored(self):
        b=PartialChannelKeyBound(make());self.assertEqual(b.factor((0,),[None,None,0]),b.factor((0,),[None]*3))
    def test_local_fixed_respected(self):
        b=PartialChannelKeyBound(make());self.assertEqual(b.factor((0,1,0),[1,None,None]),max(b.graph.weights[1,j,1] for j in (0,2)))
    def test_empty(self):
        b=PartialChannelKeyBound(make(streams=[[],[]]));self.assertEqual(b.evaluate([None]*3)['total_mass'],1)
    def test_unreadable(self):
        b=PartialChannelKeyBound(make(streams=[['z']]));self.assertEqual(b.evaluate([None]*3)['best_path_product'],0);self.assertTrue(b.search('best_path_product')['global_score_certified'])
    def test_rate_endpoints(self):
        for rate in (F(0),F(1)):
            g=make(rate=rate);b=PartialChannelKeyBound(g)
            for k in permutations(range(3)):self.assertEqual(b.evaluate(k)['total_mass'],g.evaluate(k)['total_mass'])
    def test_order2(self):
        g=make(order=2);b=PartialChannelKeyBound(g)
        for k in permutations(range(3)):self.assertEqual(b.evaluate(k)['best_path_product'],g.evaluate(k)['best_path_product'])
    def test_two_messages(self):
        g=make(streams=[['x'],['y']]);b=PartialChannelKeyBound(g)
        for k in permutations(range(3)):self.assertEqual(b.evaluate(k)['total_mass'],g.evaluate(k)['total_mass'])
    def test_exhaustive_beam(self):
        g=make();b=PartialChannelKeyBound(g)
        for o in ('total_mass','best_path_product'):
            r=b.search(o);self.assertTrue(r['global_score_certified']);self.assertEqual(r['lower_bound'],max(g.evaluate(k)[o] for k in permutations(range(3))))
    def test_narrow_beam_envelope(self):
        g=make();b=PartialChannelKeyBound(g)
        for o in ('total_mass','best_path_product'):
            r=b.search(o,width=1);truth=max(g.evaluate(k)[o] for k in permutations(range(3)));self.assertLessEqual(r['lower_bound'],truth);self.assertGreaterEqual(r['upper_bound'],truth)
    def test_cap(self):
        b=PartialChannelKeyBound(make());r=b.search('total_mass',cap=1);self.assertEqual(r['evaluated_nodes'],1);self.assertEqual(r['termination'],'cap_before_layer');self.assertGreaterEqual(r['upper_bound'],r['lower_bound'])
    def test_uniform_ties(self):
        r=PartialChannelKeyBound(make(uniform=True)).search('total_mass');self.assertTrue(r['global_score_certified']);self.assertEqual(r['key'],[0,1,2])
    def test_invalid_partial(self):
        b=PartialChannelKeyBound(make())
        for p in (None,[],[0,0,None],[False,None,None],[3,None,None],['0',None,None]):
            with self.assertRaises(ValueError):b.evaluate(p)
    def test_invalid_search(self):
        b=PartialChannelKeyBound(make())
        for kwargs in ({'objective':'posterior'},{'objective':'total_mass','width':True},{'objective':'total_mass','cap':0},{'objective':'total_mass','order':[0,0,2]}):
            with self.assertRaises(ValueError):b.search(**kwargs)

if __name__=='__main__':unittest.main()
