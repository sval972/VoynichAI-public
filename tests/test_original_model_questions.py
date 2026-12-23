import unittest
from src.statistics.original_model_questions import canonical_queries,pack_original_questions

class OriginalQuestionTests(unittest.TestCase):
    def case(self,tid='T0',mid='M0',qs=(),spec=None):return dict(origin_experiment='E1',target_id=tid,model_id=mid,original_spec=spec or dict(atom_alphabet=['a','b']),positive_queries=qs,kind='TEST')
    def test_set_dedup_preserves_repeated_units(self):self.assertEqual(canonical_queries([[[1,1],'ab'],[[0],'a'],[[1,1],'ab']]),[[[0],'a'],[[1,1],'ab']])
    def test_base_first(self):
        p=pack_original_questions([self.case('T1',qs=[[[0],'a']]),self.case()]);self.assertEqual(p['questions'][0]['positive_queries'],[])
    def test_same_predicate_keeps_both_refs(self):
        p=pack_original_questions([self.case(),self.case('T1',qs=[[[0],'a'],[[1],'b']]),self.case('T2',qs=[[[1],'b'],[[0],'a'],[[0],'a']])]);self.assertEqual(len(p['questions']),2);self.assertEqual(len(p['questions'][1]['origin_refs']),2)
    def test_never_merge_named_models(self):self.assertEqual(len(pack_original_questions([self.case(),self.case('T1','M1')])['questions']),2)
    def test_changed_original_rejected(self):
        with self.assertRaises(ValueError):pack_original_questions([self.case(),self.case('T1',spec=dict(atom_alphabet=['a']))])
    def test_duplicate_ref_and_missing_base(self):
        with self.assertRaises(ValueError):pack_original_questions([self.case(),self.case()])
        with self.assertRaises(ValueError):pack_original_questions([self.case(qs=[[[0],'a']])])
    def test_invalid_queries(self):
        for q in [[[[True],'a']],[[[],'a']],[[[0],'']],[[[-1],'a']]]:
            with self.assertRaises(ValueError):canonical_queries(q)
