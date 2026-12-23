import unittest
from fractions import Fraction as F
from tools.E278_control_spec import aggregate,exact_channel,select_fit

class UnpairedScopeTests(unittest.TestCase):
    def test_two_originals_ambiguity(self):
        c=exact_channel([('MARKED','aa','x'),('MARKED','ab','x')],[F(1),F(1)]);v=[dict(surface='x',canonical=w,prior=[1,2]) for w in ['aa','ab']];a=aggregate(v,c);self.assertEqual(a['evidence'],F(1,2));self.assertEqual(a['mode'],'aa');self.assertEqual([r['posterior'] for r in a['candidates']],[F(1,2)]*2)
    def test_weight_change_changes_output_not_prior(self):
        c=exact_channel([('MARKED','aa','x'),('MARKED','ab','x')],[F(3),F(1)]);v=[dict(surface='x',canonical=w,prior=[1,2]) for w in ['aa','ab']];a=aggregate(v,c);self.assertEqual(a['evidence'],F(5,8));self.assertEqual([r['posterior'] for r in a['candidates']],[F(3,5),F(2,5)])
    def test_empty_support_retained(self):
        a=aggregate([],exact_channel([],[]));self.assertFalse(a['supported']);self.assertEqual(a['evidence'],0);self.assertIsNone(a['mode']);self.assertIsNone(a['max_word_posterior'])
    def test_duplicate_candidates_rejected(self):
        r=dict(surface='a',canonical='a',prior=[1,2])
        with self.assertRaises(ValueError):aggregate([r,r],exact_channel([],[]))
    def test_mixed_surface_rejected(self):
        with self.assertRaises(ValueError):aggregate([dict(surface='a',canonical='a',prior=[1,2]),dict(surface='b',canonical='b',prior=[1,2])],exact_channel([],[]))
    def test_selection_has_no_answer_dependence(self):
        rows=[dict(record_id=str(i),dipl='a',spans=[]) for i in range(10)];model=dict(fitting_source_indices=list(range(8)),target_source_indices=[8,9]);ids=select_fit(rows,model,3)
        for r in rows:r['dipl']='changed';r['spans']=[dict(answer='unavailable')]
        self.assertEqual(select_fit(rows,model,3),ids);self.assertFalse(set(ids)&{8,9})
    def test_insufficient_selection_raises(self):
        with self.assertRaises(ValueError):select_fit([dict(record_id='one')],dict(fitting_source_indices=[0],target_source_indices=[]),2)

if __name__=='__main__':unittest.main()
