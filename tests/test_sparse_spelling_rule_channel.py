import unittest
from fractions import Fraction as F
from math import exp
import numpy as np
from src.statistics.sparse_spelling_rule_channel import SparseSpellingRuleChannel as C,SparseRuleDecoder as D,rule_objective,fit_rule_choices
from src.statistics.latent_abbreviation_channel import LatentSupportError
from src.statistics.wildcard_abbreviation_channel import WildcardInverseLimit

class SparseRuleTests(unittest.TestCase):
    def test_normalized_literal_rule_background_collision(self):
        s=C(['a'],2,[('a','a')]).word_statistics('a','a',[0]);self.assertAlmostEqual(s['probability'],1.)
        self.assertAlmostEqual(s['chosen_rules'][0],1/2.001);self.assertAlmostEqual(s['chosen_background'][0],.001/2.001)
    def test_actual_substring_availability(self):
        c=C(['x'],2,[('aa','x')]);a=c.word_statistics('x','aa',[0]);b=c.word_statistics('x','ab',[0])
        self.assertAlmostEqual(a['probability'],.5);self.assertAlmostEqual(b['probability'],.001/1.002)
    def test_rule_background_same_emission_retained(self):
        s=C(['x'],2,[('aa','x')]).word_statistics('x','aa',[0]);self.assertAlmostEqual(s['chosen_rules'][0]+s['chosen_background'][1],1)
    def test_fixed_base_varies_with_remaining(self):
        c=C(['x','xy'],2);self.assertEqual(c.base,{1:1.002,2:1.004})
    def test_pure_background(self):self.assertAlmostEqual(C(['x','xy'],2).word_statistics('x','aa',[])['probability'],.001/1.004)
    def test_empty_original(self):self.assertEqual(C(['x'],2).word_statistics('','',[])['probability'],1)
    def test_unsupported_original(self):self.assertEqual(C(['x'],2).word_statistics('z','a',[])['probability'],0)
    def test_unicode_spelling(self):self.assertAlmostEqual(C(['x'],2,[('üa','x')]).word_statistics('x','üa',[0])['probability'],.5)
    def test_future_availability_breaks_prefix_sharing(self):
        d=D([('aa',F(1,2)),('ab',F(1,2))],['x'],2,[('aa','x')]);s=d.observation_statistics('x',[0]);self.assertEqual(s['groups'],2);self.assertGreater(s['posterior']['aa'],s['posterior']['ab'])
    def test_equal_signature_groups_share(self):
        d=D([('aa',F(1,2)),('ab',F(1,2))],['x'],2);s=d.observation_statistics('x',[]);self.assertEqual(s['groups'],1);self.assertEqual(s['posterior'],{'aa':.5,'ab':.5})
    def test_empty_lexicon_word(self):self.assertEqual(D([('',.25),('a',.75)],['x'],2).observation_statistics('',[])['evidence'],.25)
    def test_subprobability_prior_not_renormalized(self):self.assertAlmostEqual(D([('a',.25)],['x'],1).observation_statistics('a',[])['evidence'],.25/1.001)
    def test_no_evidence_raises(self):
        with self.assertRaises(LatentSupportError):D([('a',1)],['x'],2).observation_statistics('z',[])
    def test_inverse_cap_raises(self):
        with self.assertRaises(WildcardInverseLimit):D([('aa',1)],['x'],2,max_states=1).observation_statistics('x',[])
    def test_duplicate_rules(self):
        with self.assertRaises(ValueError):C(['x'],2,[('a','x'),('a','x')])
    def test_rule_unknown_unit(self):
        with self.assertRaises(ValueError):C(['x'],2,[('a','y')])
    def test_rule_exceeds_bound(self):
        with self.assertRaises(ValueError):C(['x'],2,[('aaa','x')])
    def test_nonpositive_background(self):
        with self.assertRaises(ValueError):C(['x'],2,background=0)
    def test_duplicate_prior(self):
        with self.assertRaises(ValueError):D([('a',.5),('a',.5)],['x'],2)
    def test_invalid_prior(self):
        with self.assertRaises(ValueError):D([('a',2)],['x'],2)
    def test_theta_dimension(self):
        with self.assertRaises(ValueError):C(['x'],2,[('a','x')]).word_statistics('x','a',[])
    def test_theta_nan(self):
        with self.assertRaises(ValueError):C(['x'],2,[('a','x')]).word_statistics('x','a',[float('nan')])
    def test_underflow_is_not_zero(self):
        with self.assertRaises(FloatingPointError):C(['x'],2,[('a','x')]).word_statistics('a'*30,'a'*30,[40])
    def test_expected_count_scaling(self):
        d=D([('aa',1)],['x'],2,[('aa','x')]);s=d.observation_statistics('x',[0]);e=d.expectation([('x',3)],[0]);self.assertAlmostEqual(e['chosen_rules'][0],3*s['chosen_rules'][0])
    def test_invalid_occurrence_count(self):
        with self.assertRaises(ValueError):D([('a',1)],['x'],2).expectation([('a',0)],[])
    def test_empty_observations(self):
        with self.assertRaises(ValueError):D([('a',1)],['x'],2).expectation([],[])
    def test_gradient_and_hessian_finite_differences(self):
        contexts={(1,(0,)):3.,(2,(0,1)):5.};chosen=[2.,1.];base={1:1.1,2:1.2};theta=np.array([.2,-.3]);v,g,h=rule_objective(theta,contexts,chosen,base)
        for k in range(2):
            delta=np.zeros(2);delta[k]=1e-5;vp,gp,hp=rule_objective(theta+delta,contexts,chosen,base);vm,gm,hm=rule_objective(theta-delta,contexts,chosen,base)
            self.assertAlmostEqual(g[k],(vp-vm)/(2e-5),places=8);self.assertTrue(np.allclose(h[:,k],(gp-gm)/(2e-5),atol=1e-8,rtol=0))
    def test_distinct_fixed_bases_not_collapsed(self):
        v,g,h=rule_objective([0],{(1,(0,)):2,(2,(0,)):3},[1],{1:1.1,2:1.2});self.assertAlmostEqual(g[0],-1+2/2.1+3/2.2)
    def test_newton_matches_independent_scalar_root(self):
        fit=fit_rule_choices({(1,(0,)):10},[9],{1:2.});lo,hi=-10.,10.
        for _ in range(100):
            mid=(lo+hi)/2;g=mid-9+10*exp(mid)/(2+exp(mid))
            if g>0:hi=mid
            else:lo=mid
        self.assertLess(abs(fit['theta'][0]-(lo+hi)/2),1e-5)
    def test_invalid_context_rejected(self):
        with self.assertRaises(ValueError):rule_objective([0],{(1,(2,)):1},[0],{1:1.1})
    def test_fit_penalized_progress(self):
        d=D([('a',F(1,2)),('aa',F(1,2))],['x'],2,[('aa','x')]);f=d.fit([('a',4),('x',3),('xx',1)],3)
        self.assertEqual(len(f['trace']),4);self.assertTrue(all(b['penalized_objective']>=a['penalized_objective']-1e-8 for a,b in zip(f['trace'],f['trace'][1:])))

if __name__=='__main__':unittest.main()
