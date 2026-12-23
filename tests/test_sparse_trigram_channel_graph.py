import unittest
from fractions import Fraction as F
from itertools import product
from src.statistics.sparse_trigram_channel_graph import SparseTrigramChannelGraph
from src.statistics.trigram_channel_graph import TrigramChannelGraph
BOOK={'x':['a','b'],'y':['c'],'xx':['aa','b'],'xy':['ac']}
def make(cls=SparseTrigramChannelGraph,order=3,rate=F(3,100),enabled=True):
    start={a:F(i+1) for i,a in enumerate('abc')};pair={p:F(i+1,11) for i,p in enumerate(product('abc',repeat=2))};tri={p:F(i+1,29) for i,p in enumerate(product('abc',repeat=3))} if order==3 else None
    return cls(BOOK,start,pair,rate,tri,enabled=enabled)
class Sparse(unittest.TestCase):
    def test_empty_exact(self):self.assertEqual(make().parse([]),make(TrigramChannelGraph).parse([]))
    def test_unknown_exact(self):self.assertEqual(make().parse(['z']),make(TrigramChannelGraph).parse(['z']))
    def test_order2_exact(self):self.assertEqual(make(order=2).parse(['xxy','xx']),make(TrigramChannelGraph,order=2).parse(['xxy','xx']))
    def test_order3_exact(self):self.assertEqual(make().parse(['xxy','xx']),make(TrigramChannelGraph).parse(['xxy','xx']))
    def test_disabled_exact(self):self.assertEqual(make(enabled=False).parse(['xxx']),make(TrigramChannelGraph,enabled=False).parse(['xxx']))
    def test_zero_rate_exact(self):self.assertEqual(make(rate=0).parse(['xy','x']),make(TrigramChannelGraph,rate=0).parse(['xy','x']))
    def test_one_rate_impossible(self):self.assertEqual(make(rate=1).parse(['x','x'])['paths'],0)
    def test_root_empty_only(self):
        g=make();e,n=g.edges(['xx']);self.assertEqual(g.reachable(e,n)[0],{''})
    def test_barrier_preserves_history(self):
        g=make(rate=0);e,n=g.edges(['y','y']);r=g.reachable(e,n);self.assertEqual(r[1],r[2]);self.assertEqual(r[-1],{'cc'})
    def test_all_alternative_histories(self):
        g=make();e,n=g.edges(['xx']);self.assertEqual(g.reachable(e,n)[2],{'aa','ab','ba','bb','b'})
    def test_ends_never_larger_dense(self):
        g=make();g.parse(['xxx']);self.assertLessEqual(g.last_reachability['reachable_states'],g.last_reachability['full_history_states'])
    def test_nonempty_reduction(self):
        g=make(rate=0);g.parse(['y']);self.assertLess(g.last_reachability['reachable_states'],g.last_reachability['full_history_states'])
    def test_unreachable_suffix(self):self.assertEqual(make().parse(['xz'])['paths'],0)
    def test_lex_variable_lengths_exact(self):self.assertEqual(make(enabled=False).parse(['xx','y']),make(TrigramChannelGraph,enabled=False).parse(['xx','y']))
    def test_mass_exact(self):
        a=make();b=make(TrigramChannelGraph);e,n=a.edges(['xxx'])
        for s in ('aa','aba','bb','aaa',''):self.assertEqual(a.stream_mass(e,n,s),b.stream_mass(e,n,s))
    def test_cache_independent(self):
        a=make();b=make();a.parse(['x']);self.assertEqual(b._exact_factor_cache,{})
    def test_invalid_tokens(self):
        for tokens in ('x',[''],[1]):
            with self.assertRaises(ValueError):make().parse(tokens)
    def test_invalid_factor(self):
        for h,p in (([],'a'),('',[]),('ccc','a')):
            with self.assertRaises(ValueError):make().history_factor(h,p)
if __name__=='__main__':unittest.main()
