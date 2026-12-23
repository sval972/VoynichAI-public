"""Synthetic scientific checks for E030; no native text."""
import unittest
from src.statistics.positional_inventory import inventory,occurrences,classify

def rec(tokens,g='g1',l='l1',end=False,units=None):
    return dict(tokens=tokens,units=units or [list(t) for t in tokens],folio_group=g,locus_id=l,paragraph_end=end,split='train')
def row(s,u):return next(x for x in s['units'] if x['unit']==u)
class PositionalTests(unittest.TestCase):
    def test_hand_counted_word_vs_line(self):
        s,c,f=inventory([rec(['ar','am','am'])],'EVA','amr')
        self.assertEqual((s['tokens'],s['unit_occurrences']),(3,6))
        self.assertEqual((row(s,'m')['final'],row(s,'m')['line_final_final_count']),(2,1))
        self.assertEqual((row(s,'r')['final'],row(s,'r')['line_final_final_count']),(1,0))
        self.assertEqual(row(s,'m')['p_final_given_unit'],1)
        self.assertEqual(row(s,'m')['types'],1)
        self.assertEqual(row(s,'m')['line_roles']['interior']['final'],1)
        self.assertEqual(sum(x['occurrences'] for x in c),6)
    def test_singletons_and_only_line(self):
        s,c,_=inventory([rec(['m'])],'EVA','am')
        self.assertEqual((s['tokens'],s['unit_occurrences']),(1,1))
        live=[x for x in c if x['occurrences']]
        self.assertEqual(len(live),1)
        self.assertEqual((live[0]['word_role'],live[0]['line_role']),('singleton','only'))
        self.assertEqual(row(s,'m')['final'],1)
        self.assertIsNone(row(s,'a')['p_final_given_unit'])
    def test_unknown_is_not_nonparagraph(self):
        _,c,_=inventory([rec(['ar','am','r'],end=False)],'EVA','amr')
        self.assertTrue(all(x['paragraph_role']=='unmarked_unknown' for x in c if x['occurrences']))
    def test_type_and_folio_support(self):
        s,_,_=inventory([rec(['am']*100),rec(['am']*100,'g2','l2')],'EVA','am')
        m=row(s,'m')
        self.assertEqual((m['occurrences'],m['types'],m['folios']),(200,1,2))
        self.assertEqual(m['classification'],'insufficient_support')
        self.assertEqual(m['max_folio_fraction'],.5)
    def test_multichar_sta_identifier_is_atomic(self):
        s,_,_=inventory([rec(['ch','am','r'],units=[['C1'],['A1','M1'],['R1']])],'STA',['A1','C1','M1','R1','Z1'])
        self.assertEqual(s['unit_occurrences'],4)
        self.assertEqual(row(s,'C1')['final'],1)
        self.assertEqual(row(s,'Z1')['classification'],'insufficient_support')
    def test_nonfinal_exception(self):
        s,_,_=inventory([rec(['ma','am','m'])],'EVA','am')
        self.assertEqual((row(s,'m')['final'],row(s,'m')['nonfinal']),(2,1))
        self.assertEqual(row(s,'m')['p_final_given_unit'],2/3)
    def test_support_floors_and_classification(self):
        self.assertEqual(classify(49,10,5,49,.2),'insufficient_support')
        self.assertEqual(classify(50,9,5,50,.2),'insufficient_support')
        self.assertEqual(classify(50,10,4,50,.2),'insufficient_support')
        self.assertEqual(classify(50,10,5,50,.2),'no_observed_nonfinal')
        self.assertEqual(classify(100,10,5,95,.2),'strong_final_preference')
        self.assertEqual(classify(100,10,5,90,.2),'end_enriched')
        self.assertEqual(classify(100,10,5,20,.2),'not_end_enriched')
    def test_line_only_vs_every_word_end(self):
        every,_,_=inventory([rec(['am','am','am'])],'EVA','am')
        last,_,_=inventory([rec(['ar','ar','am'])],'EVA','amr')
        self.assertEqual(row(every,'m')['p_final_given_unit'],row(last,'m')['p_final_given_unit'])
        self.assertEqual(row(last,'m')['line_final_enrichment'],3)
        self.assertEqual(row(every,'m')['line_final_enrichment'],1)
    def test_invalid_and_duplicate(self):
        bad=rec(['am']);bad['split']='test'
        with self.assertRaises(ValueError):list(occurrences([bad],'EVA'))
        with self.assertRaises(ValueError):inventory([rec(['am']),rec(['am'])],'EVA','am')
        with self.assertRaises(ValueError):inventory([rec(['ax'])],'EVA','am')
        bad=rec(['am']);bad['paragraph_end']=None
        with self.assertRaises(ValueError):list(occurrences([bad],'EVA'))
if __name__=='__main__':unittest.main()
