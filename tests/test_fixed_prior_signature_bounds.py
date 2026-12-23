import unittest
from fractions import Fraction as F
from src.statistics.fixed_prior_signature_bounds import exclusion

class SignatureBoundTests(unittest.TestCase):
    def test_strict_source_prior_dominance(self):
        x=exclusion('b',['a','b'],{'a':F(2,3),'b':F(1,3)},{'a':1,'b':1});self.assertTrue(x['excluded']);self.assertEqual(x['reason'],'STRICT_PRIOR_DOMINANCE')
    def test_equal_prior_lexical_tie(self):self.assertEqual(exclusion('b',['a','b'],{'a':F(1,2),'b':F(1,2)},{'a':1,'b':1})['reason'],'EQUAL_PRIOR_EARLIER_SPELLING')
    def test_class_winner_not_excluded(self):self.assertFalse(exclusion('a',['a','b'],{'a':F(2,3),'b':F(1,3)},{'a':1,'b':1})['excluded'])
    def test_different_signature_cannot_force_domination(self):self.assertFalse(exclusion('b',['a','b'],{'a':F(2,3),'b':F(1,3)},{'a':1,'b':2})['excluded'])
    def test_missing_original_excluded(self):self.assertEqual(exclusion('c',['a','b'],{'a':F(1,2),'b':F(1,2)},{'a':1,'b':2})['reason'],'TRUTH_OUTSIDE_SUPPORT')
    def test_empty_support_excluded(self):self.assertTrue(exclusion('a',[],{}, {})['excluded'])
    def test_tiny_prior_gap_does_not_override_tie_allowance(self):self.assertFalse(exclusion('a',['a','b'],{'a':F(10**15,2*10**15+1),'b':F(10**15+1,2*10**15+1)},{'a':1,'b':1})['excluded'])
    def test_arbitrary_class_likelihoods_preserve_ratio(self):
        for likelihood in [F(1,100000),F(1,2),F(99,100)]:
            joint={'a':F(2,5)*likelihood,'b':F(1,5)*likelihood,'c':F(2,5)*F(1,3)};z=sum(joint.values(),F());self.assertEqual((joint['a']/z)/(joint['b']/z),2)
    def test_refinement_cannot_worsen_exclusion_bound(self):
        prior={'a':F(1,2),'b':F(1,3),'c':F(1,6)};old={w:1 for w in prior};new={w:w for w in prior}
        self.assertGreaterEqual(sum(not exclusion(w,list(prior),prior,new)['excluded'] for w in prior),sum(not exclusion(w,list(prior),prior,old)['excluded'] for w in prior))
    def test_bound_can_be_loose(self):
        # Distinct signatures may still have equal actual likelihood; no tightness.
        prior={'a':F(2,3),'b':F(1,3)};sig={'a':1,'b':2};self.assertFalse(exclusion('b',list(prior),prior,sig)['excluded']);self.assertGreater(prior['a'],prior['b'])
    def test_duplicate_candidates_rejected(self):
        with self.assertRaises(ValueError):exclusion('a',['a','a'],{'a':1},{'a':1})
    def test_missing_prior_rejected(self):
        with self.assertRaises(ValueError):exclusion('a',['a'],{}, {'a':1})

if __name__=='__main__':unittest.main()
