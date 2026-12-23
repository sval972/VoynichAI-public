import unittest
from fractions import Fraction as F
from src.statistics.line_reset import boundary_rows, BinaryLaw, ResetComparison, transport

def line(number,page='f1r',group='f1',**overrides):
    row=dict(locus_id=page+'.'+str(number),page=page,folio_group=group,split='train',
             locus_type='P0',locator='@',tokens=['ay','qa','ay'],units=[['A2'],['D1'],['A2']],
             paragraph_end=False,paragraph_start=False,source_sha256='same',
             source_line_start=number*2,source_line_end=number*2)
    row.update(overrides)
    return row

class LineResetTests(unittest.TestCase):
    def test_consecutive_numeric_not_lexical(self):
        rows,ledger=boundary_rows([line(10),line(9)],'EVA')
        cross=[r for r in rows if r['kind']=='cross']
        self.assertEqual(len(cross),1)
        self.assertEqual((cross[0]['a_locus'],cross[0]['b_locus']),('f1r.9','f1r.10'))
        self.assertTrue(cross[0]['b'])
        self.assertFalse(cross[0]['q'])

    def test_gap_and_page_barriers(self):
        rows,_=boundary_rows([line(1),line(3),line(2,page='f1v')],'EVA')
        self.assertFalse(any(r['kind']=='cross' for r in rows))

    def test_paragraph_barriers(self):
        for changes in ({'paragraph_start':True},{'paragraph_end':True}):
            pair=[line(1),line(2)]
            pair[0 if 'paragraph_end' in changes else 1].update(changes)
            rows,ledger=boundary_rows(pair,'EVA')
            self.assertFalse(any(r['kind']=='cross' for r in rows))
            self.assertEqual(ledger[0]['reason'],'paragraph_boundary')

    def test_invalid_identity_and_original_order(self):
        for rows in ([line(1),line(1)], [line(1),line(2,source_line_start=1)],
                     [line(1),line(2,source_sha256='different')], [line(1,split='test')]):
            with self.assertRaises(ValueError):
                boundary_rows(rows,'EVA')

    def test_sta_fixed_units(self):
        rows,_=boundary_rows([line(1),line(2)],'STA')
        within=[r for r in rows if r['kind']=='within']
        self.assertTrue(within[0]['b'] and within[0]['q'])

    def test_fraction_counts_unseen(self):
        rows=[dict(c=(1,1),b=False,q=True),dict(c=(1,1),b=True,q=False)]
        law=BinaryLaw(rows)
        self.assertEqual(law.base,F(1,2))
        self.assertEqual(law.probability((3,3),True),F(1,2))
        self.assertEqual(law.probability((1,1),False),F(11,21))
        self.assertEqual(1-law.probability((1,1),False),F(10,21))

    def test_zero_one_and_normalization(self):
        for event in (False,True):
            law=BinaryLaw([dict(c=(3,3),b=True,q=event)]*10)
            for c in ((3,3),(1,1)):
                for b in (None,False,True):
                    p=law.probability(c,b)
                    self.assertTrue(0<p<1)
                    self.assertEqual(p+(1-p),1)

    def test_odds_recalibration(self):
        self.assertEqual(transport(F(2,5),F(3,4),F(1,2)),F(2,3))
        self.assertEqual(transport(F(2,5),F(1,2),F(1,2)),F(2,5))

    def test_continuing_and_reset_controls(self):
        from math import log2
        within=[]
        for b in (False,True):
            for q in (False,True):
                within += [dict(kind='within',c=(3,3),b=b,q=q)]*(300 if b==q else 100)
        gains=[]
        for reset in (False,True):
            cross=[]
            for b in (False,True):
                for q in (False,True):
                    count=200 if reset else (300 if b==q else 100)
                    cross += [dict(kind='cross',c=(3,3),b=b,q=q)]*count
            model=ResetComparison(within+cross)
            gain=0
            for row in cross:
                p=model.probabilities(row)
                a,b=p['RESET'],p['CONTINUE']
                gain+=log2(float((b if row['q'] else 1-b)/(a if row['q'] else 1-a)))
            gains.append(gain/len(cross))
        self.assertGreater(gains[0],.1)
        self.assertLess(gains[1],-.1)

if __name__=='__main__':
    unittest.main()
