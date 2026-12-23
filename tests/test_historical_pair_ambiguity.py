import unittest
from fractions import Fraction as F
from src.statistics.historical_pair_ambiguity import pair_counts,lookup,oracle_bound,diagnosis

class PairTests(unittest.TestCase):
    def test_multiplicity(self):self.assertEqual(pair_counts([{'facs':'x','dipl':'a'}]*3),{'x':{'a':3}})
    def test_unicode_not_folded(self):self.assertEqual(len(pair_counts([{'facs':'é','dipl':'א'},{'facs':'e\u0301','dipl':'א'}])),2)
    def test_distinct_expansions(self):self.assertEqual(pair_counts([{'facs':'x','dipl':'aa'},{'facs':'x','dipl':'bb'}])['x'],{'aa':1,'bb':1})
    def test_empty_input_table(self):self.assertEqual(pair_counts([]),{})
    def test_empty_word_invalid(self):
        with self.assertRaises(ValueError):pair_counts([{'facs':'','dipl':'a'}])
    def test_nonstring_invalid(self):
        with self.assertRaises(ValueError):pair_counts([{'facs':2,'dipl':'a'}])
    def test_tie_lexical(self):self.assertEqual(lookup({'x':{'b':2,'a':2}},'x')['mode'],'a')
    def test_exact_choice(self):self.assertEqual(lookup({'x':{'b':1,'a':2}},'x')['empirical_choice_probability'],F(2,3))
    def test_abstain(self):self.assertIsNone(lookup({},'x')['mode'])
    def test_oracle_collision(self):self.assertEqual(oracle_bound({'x':{'a':2,'b':1},'y':{'a':1}})['word_only_oracle_bound'],F(3,4))
    def test_oracle_min_errors(self):self.assertEqual(oracle_bound({'x':{'a':2,'b':1}})['minimum_errors'],1)
    def test_oracle_all_distinct(self):self.assertEqual(oracle_bound({'x':{'a':2}})['minimum_errors'],0)
    def test_empty_oracle_invalid(self):
        with self.assertRaises(ValueError):oracle_bound({})
    def test_nonpositive_count_invalid(self):
        with self.assertRaises(ValueError):oracle_bound({'x':{'a':0}})
    def test_fold_condition_can_raise_bound(self):self.assertGreater(oracle_bound({(0,'x'):{'a':1},(1,'x'):{'b':1}})['word_only_oracle_bound'],oracle_bound({'x':{'a':1,'b':1}})['word_only_oracle_bound'])
    def test_disjoint_error_categories(self):
        for support,positive,want in [(False,False,'SUPPORT_ZERO'),(True,False,'TRUE_OUTSIDE_CANDIDATES'),(True,True,'COMPETING_TEXT_MODE')]:
            a=dict(mode='b',supported=support,truth=dict(positive_candidate=positive,exact_mode=False));self.assertEqual(diagnosis(a,'a',{},'x',[],'C','P')['category'],want)
    def test_seen_true_unseen_mode(self):
        a=dict(mode='b',supported=True,truth=dict(positive_candidate=True,exact_mode=False));self.assertTrue(diagnosis(a,'a',{'x':{'a':2}},'x',[],'C','P')['wrong_supported_seen_true_unseen_mode'])
    def test_product_ratios(self):
        a=dict(mode='b',supported=True,truth=dict(positive_candidate=True,exact_mode=False));vector=[dict(canonical=w,channel_probabilities={'C':q},source_priors={'P':p}) for w,q,p in [('a',[1,2],[1,4]),('b',[1,4],[3,4])]];self.assertEqual(diagnosis(a,'a',{},'x',vector,'C','P')['ratios']['mode_to_true_joint'],F(3,2))

if __name__=='__main__':unittest.main()
