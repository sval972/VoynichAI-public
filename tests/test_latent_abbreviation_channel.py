import unittest
from math import log
from fractions import Fraction as F
from src.statistics.latent_abbreviation_channel import LatentAbbreviationChannel as C,LatentSupportError

class LatentChannelTests(unittest.TestCase):
    def test_normalized_single_action(self):
        c=C([('MARKED','a','x')]);t=[log(3)];self.assertAlmostEqual(c.word_statistics('x','a',t)['probability'],.75);self.assertAlmostEqual(c.word_statistics('a','a',t)['probability'],.25)
    def test_multichar_consumption(self):
        c=C([('MARKED','aa','x')]);s=c.word_statistics('x','aa',[0]);self.assertAlmostEqual(s['probability'],.5);self.assertAlmostEqual(s['chosen'][0],1);self.assertEqual(s['mask_counts'],{(0,):1.})
    def test_nonmatching_zero(self):self.assertEqual(C([]).word_statistics('z','a',[])['probability'],0)
    def test_same_output_multiple_paths(self):
        s=C([('MARKED','a','a')]).word_statistics('aa','aa',[log(3)]);self.assertAlmostEqual(s['probability'],1);self.assertAlmostEqual(s['chosen'][0],1.5);self.assertAlmostEqual(s['mask_counts'][(0,)],2)
    def test_empty_identity(self):self.assertEqual(C([]).word_statistics('','',[])['probability'],1)
    def test_empty_nonidentity(self):self.assertEqual(C([]).word_statistics('a','',[])['probability'],0)
    def test_posterior_ambiguity(self):
        s=C([('MARKED','aa','x'),('MARKED','ab','x')]).observation_statistics('x',[('aa',F(1,2)),('ab',F(1,2))],[0,0]);self.assertEqual(s['posterior'],{'aa':.5,'ab':.5});self.assertEqual(s['chosen'],[.5,.5])
    def test_opportunity_integration(self):
        s=C([('MARKED','aa','x'),('MARKED','ab','x')]).observation_statistics('x',[('aa',F(1,2)),('ab',F(1,2))],[0,0]);self.assertEqual(s['mask_counts'],{(0,):.5,(1,):.5})
    def test_unsupported_raises(self):
        with self.assertRaises(LatentSupportError):C([]).observation_statistics('x',[('a',1)],[])
    def test_empty_data_rejected(self):
        with self.assertRaises(ValueError):C([]).fit([])
    def test_duplicate_markers_rejected(self):
        with self.assertRaises(ValueError):C([('MARKED','a','x')]*2)
    def test_empty_mark_consumption_rejected(self):
        with self.assertRaises(ValueError):C([('MARKED','','x')])
    def test_empty_mark_output_rejected(self):
        with self.assertRaises(ValueError):C([('MARKED','a','')])
    def test_duplicate_candidates_rejected(self):
        with self.assertRaises(ValueError):C([]).observation_statistics('a',[('a',.5),('a',.5)],[])
    def test_nonpositive_prior_rejected(self):
        with self.assertRaises(ValueError):C([]).observation_statistics('a',[('a',0)],[])
    def test_excess_prior_mass_rejected(self):
        with self.assertRaises(ValueError):C([]).observation_statistics('a',[('a',2)],[])
    def test_theta_dimensions_rejected(self):
        with self.assertRaises(ValueError):C([]).word_statistics('a','a',[0])
    def test_nonfinite_theta_rejected(self):
        with self.assertRaises(ValueError):C([('MARKED','a','x')]).word_statistics('x','a',[float('nan')])
    def test_no_marker_fit(self):
        f=C([]).fit([('a',1,[('a',1)])],2);self.assertEqual(f['theta'],());self.assertEqual(len(f['trace']),3)
    def test_fit_improves_observed_objective(self):
        f=C([('MARKED','a','x')]).fit([('x',9,[('a',1)]),('a',1,[('a',1)])],3);self.assertGreater(f['trace'][-1]['penalized_objective'],f['trace'][0]['penalized_objective'])

if __name__=='__main__':unittest.main()
