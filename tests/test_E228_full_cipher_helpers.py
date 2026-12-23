import unittest
from fractions import Fraction as F
from itertools import product
from src.statistics.trigram_channel_graph import TrigramChannelGraph
from tools.E228_full_cipher_helpers import CachedTrigramChannelGraph,gates

BOOK={'x':['a','b'],'xx':['aa','b']}
def model(cls=CachedTrigramChannelGraph,order=3,enabled=True):
    return cls(BOOK,{'a':F(2),'b':F(1)},{p:F(i+1,3) for i,p in enumerate(product('ab',repeat=2))},F(3,100),{p:F(i+1,7) for i,p in enumerate(product('ab',repeat=3))} if order==3 else None,enabled=enabled)
class Cached(unittest.TestCase):
    def test_factor_exact_all_histories_parts(self):
        g=model();h=model(TrigramChannelGraph)
        for history in g.histories:
            for plain in ('','a','b','aa','ab','ba','bb'):self.assertEqual(g.history_factor(history,plain),h.history_factor(history,plain))
    def test_cache_reuse_exact(self):
        g=model();a=g.history_factor('ab','ab');n=len(g._exact_factor_cache);self.assertEqual(a,g.history_factor('ab','ab'));self.assertEqual(n,len(g._exact_factor_cache))
    def test_parse_exact_order3(self):
        for tokens in ([],['x'],['xx'],['xxx'],['xx','x'],['z']):self.assertEqual(model().parse(tokens),model(TrigramChannelGraph).parse(tokens))
    def test_parse_exact_order2(self):self.assertEqual(model(order=2).parse(['xxxx','x']),model(TrigramChannelGraph,order=2).parse(['xxxx','x']))
    def test_disabled_exact(self):self.assertEqual(model(enabled=False).parse(['xxxx']),model(TrigramChannelGraph,enabled=False).parse(['xxxx']))
    def test_cache_separate_instances(self):
        a=model();b=model();a.history_factor('','a');self.assertEqual(b._exact_factor_cache,{})
    def test_target_mass_exact(self):
        g=model();h=model(TrigramChannelGraph);e,n=g.edges(['xxxx'])
        for s in ('aa','aaaa','bb','aba',''):self.assertEqual(g.stream_mass(e,n,s),h.stream_mass(e,n,s))
    def test_invalid_does_not_cache(self):
        g=model()
        for h,p in (('ccc','a'),([], 'a'),('',[]),('',None)):
            with self.assertRaises(ValueError):g.history_factor(h,p)
        self.assertEqual(g._exact_factor_cache,{})
    def test_gate_loss_regression_retained(self):
        ss=[dict(language=l,kind='natural',rate='0.03',arm=a,CER=.02 if a=='MATCHING_TRIGRAM' else .1,edit_errors=9,old_bigram_edit_errors=8,exact_messages=1) for l in ('LA','EN') for a in ('MATCHING_TRIGRAM','OTHER_LANGUAGE_TRIGRAM')]
        gg=gates([dict(rate='0',exact=True,known_truth_retained=True)],ss);self.assertFalse(gg['matching_no_worse_bigram_each']);self.assertTrue(gg['matching_three_percent_each'])
    def test_gate_zero_failure_retained(self):
        ss=[dict(language=l,kind='natural',rate='0.03',arm=a,CER=.01 if a=='MATCHING_TRIGRAM' else .2,edit_errors=4,old_bigram_edit_errors=8,exact_messages=1) for l in ('LA','EN') for a in ('MATCHING_TRIGRAM','OTHER_LANGUAGE_TRIGRAM')]
        self.assertFalse(gates([dict(rate='0',exact=False,known_truth_retained=True)],ss)['all_zero_exact'])
if __name__=='__main__':unittest.main()
