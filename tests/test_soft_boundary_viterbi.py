import unittest,copy
from fractions import Fraction
from src.statistics.exact_char_prior import fit_prior,ExactCharPrior,read_fraction
from src.statistics.soft_boundary_viterbi import SoftBoundaryViterbi
from tools.E703_reverse_boundary_oracle import reverse_viterbi
from tools.E698_exhaustive_boundary_oracle import enumerate_renderings,result_from_rows

def uniform():return fit_prior([],2,['A','B',' '])
def trained():return fit_prior(['AB A','B AB'],2,['A','B',' '])
def tie():
    m=fit_prior([],2,list('ABCDEFGH')+[' ']);m['context_counts']=[dict(context=['<BOS>','A'],outcomes=[[' ',1]],total=1)];return m
class Tests(unittest.TestCase):
    def test_empty_rejected(self):
        with self.assertRaises(ValueError):SoftBoundaryViterbi(uniform()).viterbi('')
    def test_space_rejected(self):
        with self.assertRaises(ValueError):SoftBoundaryViterbi(uniform()).viterbi('A B')
    def test_unknown_rejected(self):
        with self.assertRaises(ValueError):SoftBoundaryViterbi(uniform()).viterbi('Z')
    def test_missing_space_model(self):
        with self.assertRaises(ValueError):SoftBoundaryViterbi(fit_prior(['AB'],2))
    def test_order_fixed(self):
        with self.assertRaises(ValueError):SoftBoundaryViterbi(fit_prior(['A B'],0))
    def test_single_score(self):
        m=uniform();self.assertEqual(read_fraction(SoftBoundaryViterbi(m).viterbi('A')['maximum_rendering_probability']),ExactCharPrior(m).score('A'))
    def test_single_cut(self):self.assertEqual(SoftBoundaryViterbi(uniform()).viterbi('A')['best_cut_witnesses'],[[1]])
    def test_two_renderings(self):self.assertEqual(SoftBoundaryViterbi(uniform()).viterbi('AB')['admissible_renderings'],2)
    def test_no_mass_field(self):self.assertNotIn('marginal_probability',SoftBoundaryViterbi(uniform()).viterbi('AB'))
    def test_mass_skipped(self):self.assertTrue(SoftBoundaryViterbi(uniform()).viterbi('AB')['total_marginal_not_computed'])
    def test_uniform_max_formula(self):self.assertEqual(read_fraction(SoftBoundaryViterbi(uniform()).viterbi('ABAB')['maximum_rendering_probability']),Fraction(1,5)**5)
    def test_uniform_unspaced(self):self.assertEqual(SoftBoundaryViterbi(uniform()).viterbi('ABAB')['best_cut_witnesses'],[[4]])
    def test_tie_count(self):self.assertEqual(SoftBoundaryViterbi(tie()).viterbi('AB')['best_rendering_count'],2)
    def test_tie_cuts(self):self.assertEqual(SoftBoundaryViterbi(tie()).viterbi('AB')['best_cut_witnesses'],[[1,2],[2]])
    def test_preserved_case17(self):
        p=SoftBoundaryViterbi(fit_prior(['AA','BAAB'],2,['A','B',' ']));r=p.viterbi('AAAAAAA');self.assertEqual(r['best_rendering_count'],16);self.assertEqual(r['best_cut_witnesses'],[[2,3,4,5,7],[2,3,4,7]])
    def test_reverse_parity(self):
        m=trained();r=SoftBoundaryViterbi(m).viterbi('ABABBA');expected=reverse_viterbi('ABABBA',m)
        for k in expected:self.assertEqual(r[k],expected[k])
    def test_exhaustive_parity(self):
        m=trained();r=SoftBoundaryViterbi(m).viterbi('ABABBA');expected=result_from_rows(enumerate_renderings('ABABBA',m))
        for k in ['maximum_rendering_probability','best_rendering_count','best_cut_witnesses','admissible_renderings']:self.assertEqual(r[k],expected[k])
    def test_state_bound(self):self.assertLessEqual(SoftBoundaryViterbi(trained()).viterbi('ABABBA')['peak_forward_states'],2)
    def test_no_empty_words(self):
        for cuts in SoftBoundaryViterbi(trained()).viterbi('ABABBA')['best_cut_witnesses']:self.assertEqual(cuts,sorted(set(cuts)));self.assertGreater(cuts[0],0)
    def test_final_cut(self):self.assertTrue(all(c[-1]==6 for c in SoftBoundaryViterbi(trained()).viterbi('ABABBA')['best_cut_witnesses']))
    def test_witness_probability(self):
        m=trained();p=ExactCharPrior(m);text='ABABBA';r=SoftBoundaryViterbi(m).viterbi(text)
        for cuts in r['best_cut_witnesses']:
            starts=[0]+cuts[:-1];s=' '.join(text[a:b] for a,b in zip(starts,cuts,strict=True));self.assertEqual(p.score(s),read_fraction(r['maximum_rendering_probability']))
    def test_unicode(self):
        m=fit_prior(['ا ب'],2,['ا','ب',' ']);self.assertEqual(SoftBoundaryViterbi(m).viterbi('اب')['admissible_renderings'],2)
    def test_model_immutable(self):
        m=trained();old=copy.deepcopy(m);SoftBoundaryViterbi(m).viterbi('ABAB');self.assertEqual(m,old)
    def test_no_dictionary(self):self.assertTrue(SoftBoundaryViterbi(trained()).viterbi('BBBB')['no_dictionary_used'])
    def test_no_truth(self):self.assertTrue(SoftBoundaryViterbi(trained()).viterbi('AB')['no_truth_received'])
    def test_all_ties_counted_not_just_two(self):self.assertGreater(SoftBoundaryViterbi(fit_prior(['AA','BAAB'],2,['A','B',' '])).viterbi('AAAAAAA')['best_rendering_count'],2)
if __name__=='__main__':unittest.main()
