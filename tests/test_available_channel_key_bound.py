import unittest
from fractions import Fraction as F
from itertools import permutations,product
from tests.test_compiled_channel_key import make,BOOK
from src.statistics.compiled_channel_key import CompiledChannelKey
from src.statistics.compiled_length_channel_key import CompiledLengthChannelKey
from src.statistics.partial_channel_key_bound import PartialChannelKeyBound
from src.statistics.available_channel_key_bound import AvailableChannelKeyBound

def length_graph(streams=None,L=None,rate=F(3,100),uniform=False,order=3):
    g=make(streams=streams,rate=rate,uniform=uniform,order=order)
    return CompiledLengthChannelKey(BOOK,{a:g.weights[i,] for i,a in enumerate(g.alphabet)},{(a,b):g.weights[i,j] for i,a in enumerate(g.alphabet) for j,b in enumerate(g.alphabet)},rate,[list(c['tokens']) for c in g.compiled],[3]*len(g.compiled) if L is None else L,{tuple(g.alphabet[i] for i in t):w for t,w in g.weights.items() if len(t)==3} if order==3 else None)

class AvailableBound(unittest.TestCase):
    def test_consumed_target_excluded(self):
        b=AvailableChannelKeyBound(make());self.assertEqual(b.factor((0,),[None,None,2]),max(b.graph.weights[i,] for i in (0,1)));self.assertLess(b.factor((0,),[None,None,2]),PartialChannelKeyBound(b.graph).factor((0,),[None,None,2]))
    def test_repeated_role(self):
        b=AvailableChannelKeyBound(make());self.assertEqual(b.factor((0,0),[None,None,2]),max(b.graph.weights[i,i] for i in (0,1)))
    def test_distinct_roles(self):
        b=AvailableChannelKeyBound(make());self.assertEqual(b.factor((0,1),[None,None,2]),max(b.graph.weights[i,j] for i,j in ((0,1),(1,0))))
    def test_local_fixed_and_outside(self):
        b=AvailableChannelKeyBound(make());self.assertEqual(b.factor((0,1,0),[0,None,2]),b.graph.weights[0,1,0])
    def test_root_equals_old(self):
        g=make();self.assertEqual(AvailableChannelKeyBound(g).evaluate([None]*3),PartialChannelKeyBound(g).evaluate([None]*3))
    def test_all_partial_tighter(self):
        g=make();b=AvailableChannelKeyBound(g);old=PartialChannelKeyBound(g)
        for p in product((None,0,1,2),repeat=3):
            if len([v for v in p if v is not None])!=len(set(v for v in p if v is not None)):continue
            for o in ('total_mass','best_path_product'):self.assertLessEqual(b.evaluate(p)[o],old.evaluate(p)[o])
    def test_unrestricted_full_leaf(self):
        g=make();b=AvailableChannelKeyBound(g)
        for k in permutations(range(3)):
            for o in ('total_mass','best_path_product'):self.assertEqual(b.evaluate(k)[o],g.evaluate(k)[o])
    def test_length_full_leaf(self):
        g=length_graph();b=AvailableChannelKeyBound(g)
        for k in permutations(range(3)):
            for o in ('total_mass','best_path_product'):self.assertEqual(b.evaluate(k)[o],g.evaluate(k)[o])
    def test_length_root_envelope(self):
        g=length_graph();b=AvailableChannelKeyBound(g).evaluate([None]*3)
        for k in permutations(range(3)):
            for o in ('total_mass','best_path_product'):self.assertGreaterEqual(b[o],g.evaluate(k)[o])
    def test_length_empty_zero(self):self.assertEqual(AvailableChannelKeyBound(length_graph([[]],[0])).evaluate([None]*3)['total_mass'],1)
    def test_length_empty_unreachable(self):self.assertEqual(AvailableChannelKeyBound(length_graph([[]],[1])).evaluate([None]*3)['total_mass'],0)
    def test_unknown_zero(self):self.assertEqual(AvailableChannelKeyBound(length_graph([['z']],[1])).evaluate([None]*3)['total_mass'],0)
    def test_rate_endpoints(self):
        for r in (F(0),F(1)):
            g=length_graph(rate=r);b=AvailableChannelKeyBound(g)
            for k in permutations(range(3)):self.assertEqual(b.evaluate(k)['total_mass'],g.evaluate(k)['total_mass'])
    def test_order_two(self):
        g=length_graph(order=2);b=AvailableChannelKeyBound(g)
        for k in permutations(range(3)):self.assertEqual(b.evaluate(k)['best_path_product'],g.evaluate(k)['best_path_product'])
    def test_length_search_wide(self):
        g=length_graph();b=AvailableChannelKeyBound(g)
        for o in ('total_mass','best_path_product'):
            r=b.search(o);self.assertTrue(r['global_score_certified']);self.assertEqual(r['lower_bound'],max(g.evaluate(k)[o] for k in permutations(range(3))))
    def test_length_narrow_honest(self):
        g=length_graph();b=AvailableChannelKeyBound(g)
        for o in ('total_mass','best_path_product'):
            r=b.search(o,width=1);best=max(g.evaluate(k)[o] for k in permutations(range(3)));self.assertLessEqual(r['lower_bound'],best);self.assertGreaterEqual(r['upper_bound'],best)
    def test_cap(self):self.assertEqual(AvailableChannelKeyBound(length_graph()).search('total_mass',cap=1)['termination'],'cap_before_layer')
    def test_two_lengths(self):
        g=length_graph([['x'],['y']],[1,1]);b=AvailableChannelKeyBound(g)
        for k in permutations(range(3)):self.assertEqual(b.evaluate(k)['total_mass'],g.evaluate(k)['total_mass'])
    def test_uniform_ties(self):self.assertEqual(AvailableChannelKeyBound(length_graph(uniform=True)).search('total_mass')['key'],[0,1,2])
    def test_invalid_partial(self):
        b=AvailableChannelKeyBound(length_graph())
        for p in ([],[0,0,None],[False,None,None],[3,None,None]):
            with self.assertRaises(ValueError):b.evaluate(p)
    def test_unknown_subclass_rejected(self):
        class Unqualified(CompiledChannelKey):pass
        with self.assertRaises(ValueError):AvailableChannelKeyBound(make(cls=Unqualified))
    def test_factor_cache_separates_outside(self):
        b=AvailableChannelKeyBound(make());self.assertNotEqual(b.factor((0,),[None,None,0]),b.factor((0,),[None,None,2]))
    def test_old_unrestricted_leaf_is_not_attained_length_score(self):
        g=length_graph(L=[1]);old=PartialChannelKeyBound(g).evaluate([0,1,2]);new=AvailableChannelKeyBound(g).evaluate([0,1,2]);self.assertGreater(old['best_path_product'],new['best_path_product']);self.assertEqual(new['best_path_product'],g.evaluate([0,1,2])['best_path_product'])
if __name__=='__main__':unittest.main()
