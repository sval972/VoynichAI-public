import unittest
from src.statistics.exact_line_concordance import concordance,line_index
def row(token='ab',index=0,line='f1r.1',fold=0):return dict(source='retained',input_row=dict(folio_group='f1',page='f1r',locus_id=line,fold=fold,token_index=index,token=token,length=len(token)))
class ConcordanceTests(unittest.TestCase):
    def test_identical(self):self.assertEqual(concordance([row()],[row()])[0]['status'],'identical')
    def test_order_distinguishes(self):self.assertEqual(concordance([row('ab')],[row('ba')])[0]['status'],'different')
    def test_boundaries_distinguish(self):self.assertEqual(concordance([row('a'),row('b',1)],[row('ab')])[0]['status'],'different')
    def test_whole_line_distinguishes(self):self.assertEqual(concordance([row('a')],[row('a'),row('b',1)])[0]['status'],'different')
    def test_missing(self):self.assertEqual([x['status'] for x in concordance([row()],[row(line='f1r.2')])],['left_only','right_only'])
    def test_reference_retention(self):a=row();a['extra']='witness-specific';self.assertEqual(concordance([a],[row()])[0]['left_references'],[a])
    def test_empty(self):self.assertEqual(concordance([],[]),[])
    def test_noncontiguous(self):
        with self.assertRaises(ValueError):line_index([row(index=1)])
    def test_duplicate(self):
        with self.assertRaises(ValueError):line_index([row(),row()])
    def test_bad_length(self):
        a=row();a['input_row']['length']=99
        with self.assertRaises(ValueError):line_index([a])
    def test_bad_page(self):
        with self.assertRaises(ValueError):line_index([row(line='f2r.1')])
    def test_cross_fold(self):
        with self.assertRaises(ValueError):concordance([row()],[row(fold=1)])
if __name__=='__main__':unittest.main()
