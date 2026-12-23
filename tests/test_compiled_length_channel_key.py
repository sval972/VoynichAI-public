import unittest
from fractions import Fraction as F
from itertools import permutations,product
from src.statistics.compiled_length_channel_key import CompiledLengthChannelKey
from src.statistics.length_conditioned_channel_graph import LengthConditionedChannelGraph
from src.statistics.alternating_channel_key import search
from tests.test_compiled_channel_key import make,BOOK

def build(streams=None,lengths=(3,),order=3,rate=F(3,100),uniform=False,scale=F(1)):
    old=make(streams=streams,order=order,rate=rate,uniform=uniform);w={p:v*scale for p,v in old.weights.items()};u={old.alphabet[p[0]]:v for p,v in w.items() if len(p)==1};pair={tuple(old.alphabet[x] for x in p):v for p,v in w.items() if len(p)==2};tri={tuple(old.alphabet[x] for x in p):v for p,v in w.items() if len(p)==3} if order==3 else None
    return CompiledLengthChannelKey(BOOK,u,pair,rate,[c['tokens'] for c in old.compiled],lengths,tri)
def clean(r):return {k:v for k,v in r.items() if k!='score_scope'}
class CompiledLength(unittest.TestCase):
    def reference(self,order,rate):
        for L in range(7):
            g=build(lengths=[L],order=order,rate=rate)
            for key in permutations(range(3)):
                book={glyph:[''.join(g.alphabet[key[g.index[a]]] for a in p) for p in values] for glyph,values in BOOK.items()};u={g.alphabet[p[0]]:v for p,v in g.weights.items() if len(p)==1};v={tuple(g.alphabet[i] for i in p):w for p,w in g.weights.items() if len(p)==2};t={tuple(g.alphabet[i] for i in p):w for p,w in g.weights.items() if len(p)==3} if order==3 else None
                expected=LengthConditionedChannelGraph(book,u,v,rate,t).parse_length(['xxy'],L);self.assertEqual(clean(expected),clean(g.evaluate(key)['records'][0]))
    def test_order2(self):self.reference(2,F(3,100))
    def test_order3(self):self.reference(3,F(3,100))
    def test_zero_rate(self):self.reference(3,F(0))
    def test_full_loss(self):self.reference(3,F(1))
    def test_lexical_ties_all_keys(self):
        for key in permutations(range(3)):
            g=build(streams=[['xx']],lengths=[1],uniform=True,rate=0);r=g.evaluate(key)['records'][0];self.assertEqual(r['selected_plaintext'],g.alphabet[key[1]])
    def test_empty_identity(self):self.assertEqual(build(streams=[[]],lengths=[0]).evaluate([2,1,0])['best_path_product'],1)
    def test_empty_wrong_length(self):self.assertEqual(build(streams=[[]],lengths=[1]).evaluate([2,1,0])['joint_paths'],0)
    def test_unknown_zero(self):self.assertEqual(build(streams=[['z']],lengths=[1]).evaluate([0,1,2])['total_mass'],0)
    def test_impossible_length(self):self.assertEqual(build(lengths=[20]).evaluate([0,1,2])['joint_paths'],0)
    def test_two_streams_separate_lengths(self):
        g=build(streams=[['xx'],['y']],lengths=[2,1]);r=g.evaluate([0,1,2]);self.assertEqual([len(x['selected_plaintext']) for x in r['records']],[2,1])
    def test_one_unreadable_zero_joint(self):self.assertEqual(build(streams=[['x'],['y']],lengths=[0,1]).evaluate([0,1,2])['best_path_product'],0)
    def test_reset_context(self):
        g=build(streams=[['x'],['y']],lengths=[1,1]);a=build(streams=[['x']],lengths=[1]);b=build(streams=[['y']],lengths=[1]);k=[2,0,1];self.assertEqual(g.evaluate(k)['best_path_product'],a.evaluate(k)['best_path_product']*b.evaluate(k)['best_path_product'])
    def test_readonly_lengths(self):
        g=build()
        with self.assertRaises(AttributeError):g.lengths=(2,)
    def test_copy_lengths(self):
        L=[3];g=build(lengths=L);L[0]=1;self.assertEqual(g.lengths,(3,))
    def test_invalid_lengths(self):
        for L in (None,[],[True],[-1],[1.0],[1,2]):
            with self.assertRaises(ValueError):build(lengths=L)
    def test_invalid_key(self):
        with self.assertRaises(ValueError):build().evaluate([0,0,2])
    def test_cache_false(self):
        g=build();g.evaluate([0,1,2],cache=False);self.assertEqual(g._cache,{})
    def test_cache_true(self):
        g=build();self.assertIs(g.evaluate([0,1,2]),g.evaluate([0,1,2]))
    def test_scale_cancellation(self):
        a=build();b=build(scale=F(1,23))
        for k in permutations(range(3)):
            ra=clean(a.evaluate(k)['records'][0]);rb=clean(b.evaluate(k)['records'][0])
            for f in ('total_weight','best_path_weight','selected_stream_weight'):ra[f]/=23**3
            self.assertEqual(ra,rb)
    def test_alternating_monotonic(self):
        for k in permutations(range(3)):
            g=build();r=search(g,k);self.assertTrue(all(t['selected_plaintexts'][0] is None or len(t['selected_plaintexts'][0])==3 for t in r['trajectory']));self.assertTrue(all(b['score']>a['score'] for a,b in zip(r['trajectory'],r['trajectory'][1:])))
    def test_alternating_unreadable(self):self.assertEqual(search(build(lengths=[0]),[0,1,2])['stop_reason'],'unreadable')
    def test_inherited_objective_search(self):
        g=build()
        for obj in ('total_mass','best_path_product'):
            r=g.search([0,1,2],obj);self.assertEqual(r['score'],g.evaluate(r['key'])[obj])
if __name__=='__main__':unittest.main()
