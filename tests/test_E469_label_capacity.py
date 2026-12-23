import unittest
from tools.E469_label_capacity import capacity,evaluate
class LabelCapacityTests(unittest.TestCase):
    def row(self,locus='x1',text='a',plain=True):return dict(locus_id=locus,page='f71r',physical_group='f71',plain_equal=plain,both_plain=plain,literal_equal=plain,ZL_literal=text,IT_literal=text)
    def test_exact_capacity_not_confirmation(self):self.assertEqual(capacity(['a','a'],1)['status'],'NOT_REFUTED_NOT_CONFIRMED')
    def test_exceeded_lower_bound(self):self.assertEqual(capacity(['a','b'],1)['status'],'REFUTED_FIXED_LITERAL_CAPACITY')
    def test_missing_unknown(self):self.assertEqual(capacity([],30)['status'],'UNKNOWN_NO_QUALIFIED_LABELS')
    def test_multi_token_literal_no_normalization(self):self.assertEqual(capacity(['a.b','a','A','a '],3)['distinct_lower_bound'],4)
    def test_all_source_rows_retained(self):
        r=evaluate([self.row(),self.row(locus='x2',plain=False)]);self.assertEqual(r['full_source_loci'],2);self.assertEqual(r['qualified_loci'],1);self.assertEqual(r['rejected_source_indices'],[1])
    def test_source_mismatch_or_duplicates_refused(self):
        with self.assertRaises(ValueError):evaluate([self.row(),self.row()])
        a=self.row();a['IT_literal']='wrong'
        with self.assertRaises(ValueError):evaluate([a])
if __name__=='__main__':unittest.main()
