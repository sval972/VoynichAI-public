from collections import Counter
from fractions import Fraction as F
from itertools import product
import unittest
import numpy as np
from src.statistics.opportunity_abbreviation_channel import OpportunityAbbreviationChannel as Model,objective,fit_choices,ChoiceFitError
from src.statistics.conditional_abbreviation_channel import ConditionalAbbreviationChannel as Old
from tools.E267_control_spec import toy_training,toy_record

def markers(rows):return tuple(sorted({('MARKED',s['dipl']['text'],s['facs']['text']) for r in rows for s in r['spans']}))

class OpportunityTests(unittest.TestCase):
    def toy(self,variant='OPPORTUNITY_POOL'):
        rows=toy_training();return Model(markers(rows),variant).fit(rows)
    def test_gradient_finite_difference(self):
        x=np.array([.3,-.2]);m={(0,1):10,(0,):3};c=[4,2];f,g,h=objective(x,m,c)
        for i in range(2):
            delta=np.zeros(2);delta[i]=1e-5;numeric=(objective(x+delta,m,c)[0]-objective(x-delta,m,c)[0])/(2e-5);self.assertAlmostEqual(numeric,g[i],places=7)
    def test_hessian_finite_difference(self):
        x=np.array([.3,-.2]);m={(0,1):10,(0,):3};c=[4,2];f,g,h=objective(x,m,c)
        for i in range(2):
            delta=np.zeros(2);delta[i]=1e-5;numeric=(objective(x+delta,m,c)[1]-objective(x-delta,m,c)[1])/(2e-5);self.assertTrue(np.allclose(numeric,h[:,i],atol=1e-8))
    def test_strict_convex_hessian(self):self.assertGreaterEqual(float(np.min(np.linalg.eigvalsh(objective([.3,-.2],{(0,1):10},[4,2])[2]))),1-1e-10)
    def test_literal_only_no_gradient_effect(self):
        a=objective([.3],{(0,):10},[9]);b=objective([.3],{(0,):10,():10000},[9]);self.assertEqual(a[0],b[0]);self.assertTrue(np.array_equal(a[1],b[1]));self.assertTrue(np.array_equal(a[2],b[2]))
    def test_newton_residual(self):self.assertLessEqual(fit_choices({(0,):10},[9])['max_abs_gradient'],1e-5)
    def test_zero_dimension(self):self.assertEqual(fit_choices({():10},[])['weights'],())
    def test_unused_marker_ridge(self):self.assertEqual(fit_choices({():10},[0])['weights'],(F(1),))
    def test_rational_weight_rule(self):
        from math import exp
        r=fit_choices({(0,):10},[9]);self.assertEqual(r['weights'][0],F(max(1,round(exp(r['theta'][0])*1000000)),1000000))
    def test_iteration_failure_explicit(self):
        with self.assertRaises(ChoiceFitError):fit_choices({(0,):10},[9],iterations=0)
    def test_bad_penalty(self):
        with self.assertRaises(ValueError):objective([0],{(0,):10},[9],penalty=0)
    def test_bad_count(self):
        with self.assertRaises(ValueError):objective([0],{(0,):-1},[0])
    def test_duplicate_mask(self):
        with self.assertRaises(ValueError):objective([0],{(0,0):1},[0])
    def test_bad_selected_count(self):
        with self.assertRaises(ValueError):objective([0],{(0,):1},[-1])
    def test_known_opportunity_control(self):
        base=[toy_record(['',''],[('x','aa')])]*9+[toy_record(['aa'],[])];unrelated=[toy_record(['ab'],[])]*1000
        new=Model(markers(base)).fit(base+unrelated);old=Old('FULL').fit(base+unrelated)
        self.assertLess(abs(new.probability('x','aa')-F(9,10)),abs(old.probability('x','aa')-F(9,10)))
    def test_unrelated_positions_leave_weight_unchanged(self):
        base=[toy_record(['',''],[('x','aa')])]*9+[toy_record(['aa'],[])];self.assertEqual(Model(markers(base)).fit(base).fits['POOL']['weights'],Model(markers(base)).fit(base+[toy_record(['ab'],[])]*1000).fits['POOL']['weights'])
    def test_choices_normalized(self):self.assertEqual(sum(p for e,p in self.toy().choices('abb',0)),1)
    def test_position_mixture_normalized(self):self.assertEqual(sum(p for e,p in self.toy('OPPORTUNITY_POSITION').choices('abb',0)),1)
    def test_composite(self):self.assertGreater(self.toy().probability('zz','ab'),0)
    def test_ambiguity(self):
        m=self.toy();self.assertGreater(m.probability('x','a'),0);self.assertGreater(m.probability('x','b'),0)
    def test_duplicate_output_paths(self):
        rows=[toy_record(['',''],[('a','a')])];m=Model(markers(rows)).fit(rows);self.assertEqual(m.probability('a','a'),1)
    def test_empty_word(self):self.assertEqual(self.toy().probability('',''),1)
    def test_zero_support(self):self.assertEqual(self.toy().probability('q','aa'),0)
    def test_unseen_literal(self):self.assertEqual(self.toy().probability('\ue000','\ue000'),1)
    def test_no_alias_book(self):self.assertEqual(Model(()).fit([toy_record(['ab'],[])]).probability('ab','ab'),1)
    def test_unicode_exact(self):
        rows=[toy_record(['',''],[('\u0305','A')])];m=Model(markers(rows)).fit(rows);self.assertGreater(m.probability('\u0305','A'),0);self.assertEqual(m.probability('\u0305','a'),0)
    def test_invalid_variant(self):
        with self.assertRaises(ValueError):Model((),'OTHER')
    def test_invalid_inventory(self):
        with self.assertRaises(ValueError):Model((('MARKED','','x'),))
    def test_refit(self):
        with self.assertRaises(ValueError):self.toy().fit(toy_training())
    def test_counts_preserved(self):self.assertEqual(self.toy().training_statistics['POOL']['total_choice_events'],12)
    def test_probability_total_tiny(self):
        m=self.toy()
        for word in ('a','ab','abb'):
            total=sum((m.probability(''.join(s),word) for size in range(len(word)+1) for s in product('abxyz',repeat=size)),F());self.assertEqual(total,1)
    def test_composed_inverse_interface(self):
        from src.statistics.open_vocabulary_channel_decoder import OpenVocabularyChannelDecoder
        d=OpenVocabularyChannelDecoder(self.toy(),Counter(r['dipl'] for r in toy_training()));self.assertGreater(d.analyze('xy')['evidence'],0)
    def test_composed_posterior_normalized(self):
        from src.statistics.open_vocabulary_channel_decoder import OpenVocabularyChannelDecoder
        d=OpenVocabularyChannelDecoder(self.toy(),Counter(r['dipl'] for r in toy_training()));self.assertEqual(sum(c['posterior'] for c in d.analyze('xy')['candidates']),1)
    def test_support_preimages_unchanged(self):
        from src.statistics.open_vocabulary_channel_decoder import OpenVocabularyChannelDecoder
        rows=toy_training();wc=Counter(r['dipl'] for r in rows);a=OpenVocabularyChannelDecoder(self.toy(),wc);b=OpenVocabularyChannelDecoder(Old('FULL_POSITION').fit(rows),wc);self.assertEqual(a.canonical_preimages('zz'),b.canonical_preimages('zz'))

if __name__=='__main__':unittest.main()
