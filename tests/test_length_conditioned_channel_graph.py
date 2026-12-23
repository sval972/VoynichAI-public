import unittest
from fractions import Fraction as F
from itertools import product
from src.statistics.length_conditioned_channel_graph import LengthConditionedChannelGraph
from src.statistics.sparse_trigram_channel_graph import SparseTrigramChannelGraph

BOOK={'x':['a','b'],'y':['b'],'xx':['aa','b'],'xy':['ab']}
def make(cls=LengthConditionedChannelGraph,rate=F(3,100),order=3,enabled=True,scale=F(1)):
    start={'a':F(2)*scale,'b':F(1,2)*scale};pair={p:F(i+1,9)*scale for i,p in enumerate(product('ab',repeat=2))};tri={p:F(i+1,11)*scale for i,p in enumerate(product('ab',repeat=3))} if order==3 else None
    return cls(BOOK,start,pair,rate,tri,enabled=enabled)

class LengthGraph(unittest.TestCase):
    def test_empty(self):self.assertEqual(make().parse_length([],0)['selected_plaintext'],'')
    def test_empty_other(self):self.assertEqual(make().parse_length([],1)['paths'],0)
    def test_unknown(self):self.assertEqual(make().spectrum(['z']),[])
    def test_bad_boolean(self):
        with self.assertRaises(ValueError):make().parse_length(['x'],True)
    def test_bad_negative(self):
        with self.assertRaises(ValueError):make().parse_length(['x'],-1)
    def test_bad_type(self):
        with self.assertRaises(ValueError):make().parse_length(['x'],1.0)
    def test_slice_length(self):
        for r in make().spectrum(['xxx']):self.assertEqual(len(r['selected_plaintext']),r['plaintext_length'])
    def test_missing_length(self):self.assertEqual(make().parse_length(['x'],5)['total_weight'],0)
    def test_paths_compose(self):self.assertEqual(sum(r['paths'] for r in make().spectrum(['xxy'])),make(SparseTrigramChannelGraph).parse(['xxy'])['paths'])
    def test_mass_compose(self):self.assertEqual(sum((r['total_weight'] for r in make().spectrum(['xxy'])),F(0)),make(SparseTrigramChannelGraph).parse(['xxy'])['total_weight'])
    def test_best_compose(self):self.assertEqual(max(r['best_path_weight'] for r in make().spectrum(['xxy'])),make(SparseTrigramChannelGraph).parse(['xxy'])['best_path_weight'])
    def test_best_counts_compose(self):
        rows=make().spectrum(['xxxx']);old=make(SparseTrigramChannelGraph).parse(['xxxx']);self.assertEqual(sum(r['best_paths'] for r in rows if r['best_path_weight']==old['best_path_weight']),old['best_paths'])
    def test_lex_compose(self):
        rows=make().spectrum(['xxx']);old=make(SparseTrigramChannelGraph).parse(['xxx']);self.assertEqual(min(r['selected_plaintext'] for r in rows if r['best_path_weight']==old['best_path_weight']),old['selected_plaintext'])
    def test_selected_mass(self):
        g=make();edges,n=g.edges(['xxx'])
        for r in g.spectrum(['xxx']):self.assertEqual(r['selected_stream_weight'],g.stream_mass(edges,n,r['selected_plaintext']))
    def test_scale_slices(self):
        a=make().spectrum(['xxx']);b=make(scale=F(1,23)).spectrum(['xxx'])
        for x,y in zip(a,b):
            L=x['plaintext_length'];self.assertEqual(y['selected_plaintext'],x['selected_plaintext']);self.assertEqual(y['best_paths'],x['best_paths']);self.assertEqual(y['selected_stream_conditional_mass'],x['selected_stream_conditional_mass'])
            for f in ('total_weight','best_path_weight','selected_stream_weight'):self.assertEqual(y[f],x[f]/23**L)
    def test_order2(self):self.assertEqual(sum(r['paths'] for r in make(order=2).spectrum(['xxy'])),make(SparseTrigramChannelGraph,order=2).parse(['xxy'])['paths'])
    def test_barriers(self):self.assertEqual(sum(r['paths'] for r in make().spectrum(['x','xy'])),make(SparseTrigramChannelGraph).parse(['x','xy'])['paths'])
    def test_rate_endpoints(self):
        for rate in (F(0),F(1)):
            rows=make(rate=rate).spectrum(['xx','y']);old=make(SparseTrigramChannelGraph,rate=rate).parse(['xx','y']);self.assertEqual(sum(r['paths'] for r in rows),old['paths'])
    def test_disabled(self):self.assertEqual(sum(r['paths'] for r in make(enabled=False).spectrum(['xxy'])),make(SparseTrigramChannelGraph,enabled=False).parse(['xxy'])['paths'])
    def test_uniform_length_ties(self):
        g=LengthConditionedChannelGraph({'x':['a','b']},{'a':F(1),'b':F(1)},{p:F(1) for p in product('ab',repeat=2)},0);r=g.parse_length(['x'],1);self.assertEqual((r['best_plaintext_minimum'],r['best_plaintext_maximum'],r['best_paths']),('a','b',2))

if __name__=='__main__':unittest.main()
