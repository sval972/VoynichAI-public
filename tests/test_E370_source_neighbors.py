import unittest
from tools.E370_source_neighbors import inventory,predictions
def target(source='ZL',n=4,**kw):
    r=dict(source_id=source,page='f76r',locus_number=n,split='train',locus_type='L0',locator='*',text_without_comments='s',paragraph_start=False);r.update(kw);return r
def rows(n=4,**kw):return [target(s,n) for s in ('ZL','IT')]+[target(s,n+1,locus_type='P0',locator='=',text_without_comments='qokedy',paragraph_start=True,**kw) for s in ('ZL','IT')]
class Check(unittest.TestCase):
    def test_neighbors(self):self.assertEqual(predictions(inventory(rows(),[4]))['S2'],'PASS')
    def test_missing(self):self.assertEqual(predictions(inventory(rows()[:2],[4]))['S2'],'UNKNOWN')
    def test_wrong_following(self):
        rs=rows();rs[-1]['locator']='+';self.assertEqual(predictions(inventory(rs,[4]))['S2'],'FAIL')
    def test_wrong_target(self):
        rs=rows();rs[0]['text_without_comments']='o'
        with self.assertRaises(ValueError):inventory(rs,[4])
    def test_numeric_order(self):self.assertEqual([r['locus_number'] for r in inventory(rows(14)+rows(4),[14,4])],[4,4,14,14])
    def test_witness_uncertainty(self):
        rs=rows();rs[-1]['paragraph_start']=False;self.assertEqual(predictions(inventory(rs,[4]))['S3'],'FAIL')
    def test_protected(self):
        rs=rows();rs[0]['split']='test'
        with self.assertRaises(ValueError):inventory(rs,[4])
    def test_no_cross_page_join(self):
        rs=rows();rs[-1]['page']='f76v';self.assertIsNone(inventory(rs,[4])[-1]['following'])
if __name__=='__main__':unittest.main()
