import unittest
from tools.E466_catalog_candidates import ledger as original
from tools.E466_catalog_candidates_v2 import ledger
class DuplicateCatalogTests(unittest.TestCase):
    def row(self,identifier='LJS 180:',number=1):return '<ul class="ul_documents"><li><span class="item-id">'+identifier+'</span><span class="item-origin">(India, 1500, Description)</span><a href="/Data/0001/html/ljs180_'+str(number)+'.html">Browse</a><a href="/Data/0001/ljs180_'+str(number)+'/data/ljs180_'+str(number)+'_TEI.xml">TEI</a></li></ul>'
    def test_duplicate_rows_preserved(self):
        r=ledger(self.row(number=1)+self.row(number=2));self.assertEqual(len(r),2);self.assertEqual([v['source_ordinal'] for v in r],[0,1]);self.assertEqual(r[0]['item_id_text'],r[1]['item_id_text']);self.assertNotEqual(r[0]['tei_url'],r[1]['tei_url']);self.assertTrue(all(v['eligible'] for v in r))
    def test_missing_refused(self):
        with self.assertRaises(ValueError):ledger(self.row(identifier=''))
    def test_unique_rows_unchanged(self):
        text=self.row(identifier='LJS 1:',number=1)+self.row(identifier='LJS 2:',number=2);self.assertEqual(ledger(text),original(text))
if __name__=='__main__':unittest.main()
