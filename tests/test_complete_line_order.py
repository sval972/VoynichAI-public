import unittest
from fractions import Fraction as F
from src.statistics.complete_line_order import blocks,order_law,readiness,summarize

def block(words,fixed=(),group='f1'):
    return dict(id='fixture',group=group,page=group+'r',lines=[dict(words=w,paragraph_start=i in fixed,paragraph_end=False) for i,w in enumerate(words)])
def line(i,**overrides):
    r=dict(locus_id='f1r.'+str(i),page='f1r',folio_group='f1',split='train',source_sha256='source',
        source_line_start=i,source_line_end=i,paragraph_start=False,paragraph_end=False,tokens=['a','b','c'],units=[['A'],['B'],['C']])
    r.update(overrides);return i,r
def ledger(n):
    return [dict(locus='f1r.'+str(i),eligible=i<n,next_locus='f1r.'+str(i+1) if i<n else None) for i in range(1,n+1)]

class LineOrderTests(unittest.TestCase):
    def test_normalization_all_orders_and_duplicate_identity(self):
        law=order_law(block([['a']*3]*4));self.assertEqual(len(law['orders']),24)
        for m in ('INVENTORY','LENGTH','WORD_STATE'):
            self.assertEqual(sum(F(r['p'][m]) for r in law['orders']),1)
            self.assertTrue(all(F(r['p'][m])==F(1,24) for r in law['orders']))
    def test_paragraph_fixed_positions(self):
        law=order_law(block([['a']*3]*4,(0,3)))
        self.assertEqual([r['order'] for r in law['orders']],[[0,1,2,3],[0,2,1,3]])
    def test_reversal_same_scores(self):
        law=order_law(block([['a']*3,['a','b','b'],['b']*4,['c']*5]))
        d={tuple(r['order']):r for r in law['orders']}
        for order,r in d.items():
            reverse=d[order[::-1]];self.assertEqual((r['S'],r['D'],r['p']),(reverse['S'],reverse['D'],reverse['p']))
    def test_shared_types_not_occurrence_pairs(self):
        law=order_law(block([['a','a','b'],['a','a','c'],['d']*3,['e']*3]))
        original=law['orders'][0];self.assertEqual(original['S'],1)
    def test_lexical_affinity_positive_and_negative(self):
        pos=order_law(block([['a']*3,['a']*3,['b']*3,['b']*3]));neg=order_law(block([['a']*3,['b']*3,['a']*3,['b']*3]))
        self.assertGreater(F(pos['orders'][0]['p']['WORD_STATE']),F(1,24))
        self.assertLess(F(neg['orders'][0]['p']['WORD_STATE']),F(1,24))
    def test_length_only_signal_and_no_lexical_addition(self):
        law=order_law(block([['a']*3,['a']*3,['a']*10,['a']*10]))
        self.assertGreater(F(law['orders'][0]['p']['LENGTH']),F(1,24))
        self.assertTrue(all(r['p']['WORD_STATE']==r['p']['LENGTH'] for r in law['orders']))
    def test_disjoint_chunking_and_leftovers(self):
        b,meta=blocks([line(i) for i in range(1,11)],ledger(10),'EVA')
        self.assertEqual(len(b),2);self.assertEqual(meta['leftover_loci'],['f1r.9','f1r.10'])
        self.assertEqual([r['locus'] for r in b[1]['lines']],['f1r.5','f1r.6','f1r.7','f1r.8'])
    def test_missing_gap_not_bridged(self):
        ls=[line(i) for i in range(1,7)];edges=ledger(6);edges[1].update(eligible=False,next_locus='f1r.3')
        b,meta=blocks(ls,edges,'STA');self.assertEqual(len(b),1)
        self.assertEqual(b[0]['lines'][0]['locus'],'f1r.3');self.assertEqual(meta['leftover_loci'],['f1r.1','f1r.2'])
    def test_refuse_protected_group_source_or_paragraph_bridge(self):
        for override in ({'split':'validation'},{'folio_group':'f2'},{'source_sha256':'other'},{'paragraph_start':True}):
            ls=[line(i,**(override if i==2 else {})) for i in range(1,5)]
            with self.assertRaises(ValueError):blocks(ls,ledger(4),'EVA')
    def test_fixed_all_is_deterministic(self):
        law=order_law(block([['a']*3]*4,range(4)))
        self.assertEqual(len(law['orders']),1);self.assertFalse(readiness([law])['ready'])
        s=summarize([law]);self.assertEqual(s['gains']['word_over_length']['equal_group'],0)
    def test_equal_group_weight_and_reproducible_bootstrap(self):
        a=order_law(block([['a']*3,['a']*3,['b']*3,['b']*3],group='f1'))
        b=order_law(block([['a']*3,['b']*3,['a']*3,['b']*3],group='f2'))
        s=summarize([a]*5+[b]);self.assertEqual(s,summarize([a]*5+[b]))
        expected=sum(g['gains']['word_over_length'] for g in s['groups'])/2
        self.assertAlmostEqual(s['gains']['word_over_length']['equal_group'],expected)
        self.assertNotEqual(s['gains']['word_over_length']['pooled'],expected)
