import unittest
from fractions import Fraction as F
from itertools import product
from src.statistics.trigram_channel_graph import TrigramChannelGraph
from src.statistics.component_channel_graph import ComponentChannelGraph
from src.statistics.context_reading_graph import uniform_weights

BOOK={'x':['a','b'],'xx':['aa','b'],'y':['b']}
def make(book=BOOK,rate=F(3,100),trigrams=True,enabled=True):
    start,trans=uniform_weights(book)
    triple={p:F(1) for p in product(sorted(start),repeat=3)} if trigrams is True else trigrams
    return TrigramChannelGraph(book,start,trans,rate,triple,enabled=enabled)
def clean(r):return {k:v for k,v in r.items() if k!='score_scope'}

class TrigramChannel(unittest.TestCase):
    def test_empty(self):self.assertEqual(make().parse([])['total_weight'],1)
    def test_unknown(self):self.assertEqual(make().parse(['z'])['paths'],0)
    def test_disabled_order2(self):
        g=make(trigrams=None,enabled=False);old=ComponentChannelGraph(BOOK,*uniform_weights(BOOK),F(3,100),enabled=False)
        self.assertEqual(clean(g.parse(['xxxx','y'])),clean(old.parse(['xxxx','y'])))
    def test_enabled_order2(self):
        g=make(trigrams=None);old=ComponentChannelGraph(BOOK,*uniform_weights(BOOK),F(3,100))
        self.assertEqual(clean(g.parse(['xxxx','y'])),clean(old.parse(['xxxx','y'])))
    def test_uniform_order3(self):self.assertEqual(clean(make().parse(['xxxx'])),clean(make(trigrams=None).parse(['xxxx'])))
    def test_first_start_second_pair_third_triple(self):
        g=TrigramChannelGraph({'x':['a']},{'a':F(2)},{('a','a'):F(3)},0,{('a','a','a'):F(5)})
        self.assertEqual(g.history_factor('','aaa'),(F(30),'aa'))
    def test_history_cross_barrier(self):
        g=TrigramChannelGraph({'x':['a']},{'a':F(2)},{('a','a'):F(3)},0,{('a','a','a'):F(5)})
        self.assertEqual(g.parse(['x','x','x'])['total_weight'],F(30)*F(17,36)**2)
    def test_internal_component_history(self):
        g=TrigramChannelGraph({'x':['ab'],'y':['a']},{'a':F(2),'b':F(1)},{p:F(3) for p in product('ab',repeat=2)},0,{p:F(5) for p in product('ab',repeat=3)})
        self.assertEqual(g.parse(['x','y'])['total_weight'],F(30)*F(19,36))
    def test_final_unary(self):self.assertEqual(make({'x':['a']},0).parse(['x'])['total_weight'],1)
    def test_zero_rate(self):self.assertEqual(make(rate=0).parse(['xx'])['paths'],2)
    def test_one_rate_barrier(self):self.assertEqual(make(rate=1).parse(['x','x'])['paths'],0)
    def test_all_equal_best_ties(self):
        r=make({'x':['a','b']},0).parse(['x']);self.assertEqual(r['best_paths'],2);self.assertFalse(r['unique_best_plaintext']);self.assertEqual((r['best_plaintext_minimum'],r['best_plaintext_maximum']),('a','b'))
    def test_backward_variable_length_lex(self):
        r=make(rate=0,enabled=False).parse(['xx','y']);self.assertEqual(r['best_plaintext_minimum'],'aab');self.assertEqual(r['best_plaintext_maximum'],'bbb')
    def test_aggregated_mass_exceeds_best_path(self):
        r=make(rate=F(3,100)).parse(['xx']);self.assertGreaterEqual(r['selected_stream_weight'],r['best_path_weight'])
    def test_best_path_is_not_aggregated_mode(self):
        b={'x':['a'],'xx':['aa','b']};tri={p:F(1) for p in product('ab',repeat=3)}
        g=TrigramChannelGraph(b,{'a':F(1),'b':F(3,2)},{p:F(1) for p in product('ab',repeat=2)},0,tri,enabled=False)
        r=g.parse(['xx']);e,n=g.edges(['xx']);self.assertEqual(r['selected_plaintext'],'b');self.assertEqual(r['best_path_weight'],F(3,2));self.assertEqual(g.stream_mass(e,n,'aa'),2)
    def test_unknown_target_mass(self):
        g=make();e,n=g.edges(['x']);self.assertEqual(g.stream_mass(e,n,'c'),0)
    def test_incomplete_triples(self):
        with self.assertRaises(ValueError):make(trigrams={})
    def test_invalid_triple_values(self):
        for v in (0,-1,.5,True):
            w={p:F(1) for p in product('ab',repeat=3)};w[('a','a','a')]=v
            with self.assertRaises(ValueError):make(trigrams=w)
    def test_invalid_history(self):
        for h in ('abc','c',None):
            with self.assertRaises(ValueError):make().history_factor(h,'a')
    def test_invalid_plain(self):
        for p in (None,'c'):
            with self.assertRaises(ValueError):make().history_factor('',p)
    def test_empty_edge_preserves_history(self):self.assertEqual(make().history_factor('ab',''),(F(1),'ab'))
    def test_invalid_stream(self):
        g=make();e,n=g.edges(['x'])
        with self.assertRaises(ValueError):g.stream_mass(e,n,None)
    def test_empty_mass(self):
        g=make();e,n=g.edges([]);self.assertEqual(g.stream_mass(e,n,''),1)

if __name__=='__main__':unittest.main()
