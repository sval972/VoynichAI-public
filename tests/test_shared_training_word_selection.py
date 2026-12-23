import unittest
from src.statistics.shared_training_word_selection import select_types,VIEWS
class SharedSelectionTests(unittest.TestCase):
    def rows(self,words=('bbb','aaa')):
        return [dict(view=v,locus_type='P0',locus_id='f1r.1',page='f1r',folio_group='f1',split='train',tokens=list(words)) for v in VIEWS]
    def choose(self,rows,**kw):return select_types(rows,dict(f1=dict(split='train',pages=['f1r'])),min_count=1,min_groups=1,**kw)
    def test_tie_is_literal_order(self):self.assertEqual(self.choose(self.rows())['selected_words'],['aaa','bbb'])
    def test_minimum_not_merged_frequency(self):
        rs=self.rows(('aaa','bbb'));rs[0]['tokens']=['aaa']*20+['bbb']*2;rs[1]['tokens']=['aaa']+['bbb']*2;self.assertEqual(self.choose(rs)['selected_words'],['bbb','aaa'])
    def test_excludes_original_queries(self):self.assertEqual(self.choose(self.rows(),excluded=['aaa'])['selected_words'],['bbb'])
    def test_group_support_is_physical(self):
        r=select_types(self.rows(('aaa',)*10),dict(f1=dict(split='train',pages=['f1r'])),min_count=1,min_groups=2);self.assertEqual(r['selected_words'],[])
    def test_row_order_does_not_select_words(self):self.assertEqual(self.choose(self.rows()),self.choose(self.rows()[::-1]))
    def test_protected_rows_refused(self):
        rs=self.rows();rs[0]['split']='validation'
        with self.assertRaises(ValueError):self.choose(rs)
    def test_duplicate_and_empty_common_refusal(self):
        rs=self.rows()
        with self.assertRaises(ValueError):self.choose(rs+[rs[0]])
        self.assertEqual(self.choose(rs[:1])['selected_words'],[])
if __name__=='__main__':unittest.main()
