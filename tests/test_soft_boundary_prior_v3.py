import unittest,copy,math
from fractions import Fraction
from src.statistics.exact_char_prior import fit_prior,read_fraction,ExactCharPrior
from src.statistics.soft_boundary_prior_v3 import SoftBoundaryPrior
from tools.E698_exhaustive_boundary_oracle import enumerate_renderings,result_from_rows

def uniform():return fit_prior([],2,['A','B',' '])
def trained():return fit_prior(['AB A','B AB','A B'],2,['A','B',' '])
def custom_tie():
    m=fit_prior([],2,list('ABCDEFGH')+[' ']);m['context_counts']=[dict(context=['<BOS>','A'],outcomes=[[' ',1]],total=1)];return m
class Tests(unittest.TestCase):
    def test_requires_space(self):
        with self.assertRaises(ValueError):SoftBoundaryPrior(fit_prior(['AB'],2))
    def test_requires_order2(self):
        with self.assertRaises(ValueError):SoftBoundaryPrior(fit_prior(['A B'],0))
    def test_reject_empty(self):
        with self.assertRaises(ValueError):SoftBoundaryPrior(uniform()).exact('')
    def test_reject_space(self):
        with self.assertRaises(ValueError):SoftBoundaryPrior(uniform()).exact('A B')
    def test_reject_unknown(self):
        with self.assertRaises(ValueError):SoftBoundaryPrior(uniform()).exact('AX')
    def test_reject_nonstring(self):
        with self.assertRaises(ValueError):SoftBoundaryPrior(uniform()).exact(['A'])
    def test_log_reject_space(self):
        with self.assertRaises(ValueError):SoftBoundaryPrior(uniform()).log_mass(' A')
    def test_single_letter_no_gap(self):
        m=uniform();r=SoftBoundaryPrior(m).exact('A');self.assertEqual(read_fraction(r['marginal_probability']),ExactCharPrior(m).score('A'));self.assertEqual(r['best_cut_witnesses'],[[1]])
    def test_two_gap_choices(self):self.assertEqual(SoftBoundaryPrior(uniform()).exact('AB')['admissible_renderings'],2)
    def test_eight_gap_strings(self):self.assertEqual(SoftBoundaryPrior(uniform()).exact('ABAB')['admissible_renderings'],8)
    def test_mass_not_max(self):
        r=SoftBoundaryPrior(uniform()).exact('AB');self.assertGreater(read_fraction(r['marginal_probability']),read_fraction(r['maximum_rendering_probability']))
    def test_uniform_formula(self):
        n=6;p=Fraction(1,5);r=SoftBoundaryPrior(uniform()).exact('A'*n);self.assertEqual(read_fraction(r['marginal_probability']),p**(n+1)*(1+p)**(n-1))
    def test_uniform_best_unspaced(self):self.assertEqual(SoftBoundaryPrior(uniform()).exact('ABA')['best_cut_witnesses'],[[3]])
    def test_exact_tie(self):self.assertEqual(SoftBoundaryPrior(custom_tie()).exact('AB')['best_rendering_count'],2)
    def test_tie_cuts(self):self.assertEqual(SoftBoundaryPrior(custom_tie()).exact('AB')['best_cut_witnesses'],[[1,2],[2]])
    def test_tie_mass(self):
        r=SoftBoundaryPrior(custom_tie()).exact('AB');self.assertEqual(read_fraction(r['marginal_probability']),2*read_fraction(r['maximum_rendering_probability']))
    def test_training_parity(self):
        m=trained();expected=result_from_rows(enumerate_renderings('ABABA',m));actual=SoftBoundaryPrior(m).exact('ABABA')
        for k in expected:self.assertEqual(actual[k],expected[k])
    def test_logs_agree(self):
        p=SoftBoundaryPrior(trained());r=p.exact('ABABA');v=read_fraction(r['marginal_probability']);self.assertAlmostEqual(p.log_mass('ABABA'),math.log(v.numerator)-math.log(v.denominator),places=12)
    def test_state_bound(self):self.assertLessEqual(SoftBoundaryPrior(trained()).exact('ABABABAB')['peak_forward_states'],2)
    def test_probability_bounded(self):self.assertLessEqual(read_fraction(SoftBoundaryPrior(trained()).exact('ABAB')['marginal_probability']),1)
    def test_input_preserved(self):
        m=trained();old=copy.deepcopy(m);SoftBoundaryPrior(m).exact('ABABA');self.assertEqual(m,old)
    def test_not_dictionary(self):self.assertTrue(SoftBoundaryPrior(trained()).exact('BBBBBBBB')['no_dictionary_used'])
    def test_unicode(self):
        p=SoftBoundaryPrior(fit_prior(['ا ب'],2,['ا','ب',' ']));self.assertEqual(p.exact('اب')['admissible_renderings'],2)
    def test_no_leading_trailing_or_repeated_spaces(self):
        for r in enumerate_renderings('ABAB',trained()):self.assertFalse(r['rendered_text'].startswith(' ') or r['rendered_text'].endswith(' ') or '  ' in r['rendered_text'])
    def test_no_truth(self):self.assertTrue(SoftBoundaryPrior(trained()).exact('AB')['no_truth_received'])
    def test_preserved_case17_prefix_witness_order(self):
        p=SoftBoundaryPrior(fit_prior(['AA','BAAB'],2,['A','B',' ']));r=p.exact('AAAAAAA');self.assertEqual(r['best_rendering_count'],16);self.assertEqual(r['best_cut_witnesses'],[[2,3,4,5,7],[2,3,4,7]])
    def test_registered_long_log_tolerance(self):
        p=SoftBoundaryPrior(fit_prior([],2,['A',' ']));actual=p.log_mass('A'*4096);expected=4097*math.log(0.25)+4095*math.log1p(0.25);self.assertLess(abs(actual-expected),1e-10)
if __name__=='__main__':unittest.main()
