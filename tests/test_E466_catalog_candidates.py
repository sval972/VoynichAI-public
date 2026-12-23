import unittest
from tools.E466_catalog_candidates import interval,ledger
class CatalogCandidateTests(unittest.TestCase):
    def test_year_and_estimate(self):self.assertEqual(interval('ca. 1490'),dict(status='parsed',interval=[1490,1490],qualifier='ca.'))
    def test_intervals(self):self.assertEqual(interval('between 1400 and 1499')['interval'],[1400,1499]);self.assertEqual(interval('1400-1499')['interval'],[1400,1499])
    def test_century(self):self.assertEqual(interval('15th century')['interval'],[1401,1500])
    def test_unknown_preserved(self):
        for t in ['V.S. 1500 (1443)','A.H. 950','145-?','1700-1500','before 1600']:self.assertIsNone(interval(t)['interval'])
    def html(self,origin,identifier='LJS 1:'):return '<ul class="ul_documents"><li><span class="item-id">'+identifier+'</span><span class="item-origin">'+origin+'</span><span class="item-name">WITHHELD_TITLE</span><a href="/Data/0001/html/ljs1.html">Browse</a><a href="/Data/0001/ljs1/data/ljs1_TEI.xml">TEI</a></li></ul>'
    def test_selection_and_omitted_title(self):
        a=ledger(self.html('(India?, ca. 1490, Description &amp; detail)'))[0];self.assertTrue(a['eligible']);self.assertEqual(a['origin_text'],'(India?, ca. 1490, Description & detail)');self.assertNotIn('WITHHELD_TITLE',str(a));self.assertFalse(ledger(self.html('(India, between 1500 and 1900, Description)'))[0]['eligible'])
    def test_missing_duplicate_id(self):
        with self.assertRaises(ValueError):ledger(self.html('(India, 1500, D)',identifier=''))
        with self.assertRaises(ValueError):ledger(self.html('(India, 1500, D)')+self.html('(India, 1500, D)'))
if __name__=='__main__':unittest.main()
