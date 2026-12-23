import unittest
from src.statistics.word_identity_filter import restrict_word_identities as restrict
class FilterTests(unittest.TestCase):
    def tables(self):return [dict(status='COMPLETE',rows=[
        dict(bindings=[[0,'a']],supports=[[0,0],[1,1]]),
        dict(bindings=[[0,'aa']],supports=[[1,0]]),
        dict(bindings=[[1,'b']],supports=[[0,2]])])]
    def test_no_hint_preserves_order(self):self.assertEqual(restrict(self.tables(),[],3)['retained_original_row_indices'],[[0,1,2]])
    def test_all_cuts_and_raws(self):self.assertEqual(restrict(self.tables(),[[0,0]],3)['retained_original_row_indices'],[[0,1]])
    def test_second_raw_can_support_hint(self):self.assertEqual(restrict(self.tables(),[[0,1]],3)['retained_original_row_indices'],[[0]])
    def test_absent_identity_is_empty_factor(self):self.assertEqual(restrict(self.tables(),[[0,3]],4)['groups'],[[]])
    def test_duplicate_group_rejected(self):
        with self.assertRaises(ValueError):restrict(self.tables(),[[0,0],[0,1]],3)
    def test_incomplete_rejected(self):
        t=self.tables();t[0]['status']='CENSORED'
        with self.assertRaises(ValueError):restrict(t,[],3)
    def test_bad_index_rejected(self):
        for hint in [[[True,0]],[[0,-1]],[[1,0]],[[0,3]]]:
            with self.assertRaises(ValueError):restrict(self.tables(),hint,3)
    def test_source_unchanged(self):
        t=self.tables();before=repr(t);restrict(t,[[0,1]],3);self.assertEqual(repr(t),before)
    def test_nonud_wrong_identity_can_fit_same_key(self):
        # K(0)=a, K(1)=aa makes words 01 and 10 both aaa.
        t=[dict(status='COMPLETE',rows=[dict(bindings=[[0,'a'],[1,'aa']],supports=[[0,0],[0,1]])])]
        self.assertEqual(restrict(t,[[0,1]],2)['groups'],[[[[0,'a'],[1,'aa']]]])
