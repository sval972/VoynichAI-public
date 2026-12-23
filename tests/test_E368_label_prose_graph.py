import unittest
from tools.E368_label_prose_graph import assess,pairing,occurrences,graph,rank
def row(source='ZL',locus='f71r.2',token='oteos',kind='Lz',group='f71',**kw):
    r=dict(source_id=source,locus_id=locus,text_without_comments=token,strict_tokens=token.split('.'),segments=token.split('.'),flags=[],invalid_locus=False,boundaries=['certain']*(len(token.split('.'))-1),split='train',locus_type=kind,folio_group=group,locator='@',page=locus.split('.')[0]);r.update(kw);return r
class Check(unittest.TestCase):
    def test_pair(self):self.assertTrue(pairing([row(),row(source='IT')])[0]['corroborated'])
    def test_full_literal_mismatch(self):self.assertFalse(pairing([row(),row(source='IT',token='oteos.arar')])[0]['corroborated'])
    def test_missing(self):self.assertEqual(pairing([row()])[0]['reasons'],['missing_witness'])
    def test_multiplicity(self):self.assertEqual(graph(occurrences([row(token='arar.arar')],'ZL'))[0]['label_occurrences'],2)
    def test_other(self):self.assertEqual(occurrences([row(kind='Cc')],'ZL'),[])
    def test_uncertainty(self):self.assertFalse(assess(row(boundaries=['uncertain']))['qualified'])
    def test_physical_groups(self):
        rs=[row(group='f85_f86',locus='f85r.1'),row(group='f85_f86',locus='f86v.1'),row(group='f43',kind='P0',locus='f43r.1'),row(group='f44',kind='P0',locus='f44r.1')]
        self.assertFalse(graph(occurrences(rs,'ZL'))[0]['candidate'])
    def test_complete_single(self):self.assertFalse(any(e['complete_single_label'] for e in occurrences([row(token='oteos.arar')],'ZL')))
    def test_protected(self):
        with self.assertRaises(ValueError):assess(row(split='test'))
    def test_invalid_and_flags(self):
        for r in (row(invalid_locus=True),row(flags=['truncated'])):self.assertFalse(assess(r)['qualified'])
    def test_type_disagreement(self):self.assertFalse(pairing([row(),row(source='IT',kind='P0')])[0]['corroborated'])
    def test_duplicate(self):
        with self.assertRaises(ValueError):pairing([row(),row()])
    def test_rank(self):
        nodes=[dict(token=t,label_groups=['a','b'],prose_groups=['c','d'],total_groups=['a','b','c','d'],candidate=True) for t in ('bbbb','aa','ab')]
        self.assertEqual([n['token'] for n in rank(nodes)],['aa','ab','bbbb'])
if __name__=='__main__':unittest.main()
