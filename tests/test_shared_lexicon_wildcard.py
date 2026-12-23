import unittest
from fractions import Fraction as F
from math import log
from src.statistics.shared_lexicon_wildcard import SharedLexiconWildcard as G
from src.statistics.wildcard_abbreviation_channel import LengthOnlyAbbreviationChannel as W, WildcardInverseLimit
from src.statistics.latent_abbreviation_channel import LatentSupportError

class SharedLexiconTests(unittest.TestCase):
    def compare(self, prior, units, bound, raw, theta):
        g = G(prior,units,bound); actual=g.observation_statistics(raw,None,theta)
        positive=[(w,p) for w,p in prior if W(units,bound).word_statistics(raw,w,theta)['probability']>0]
        expected=W(units,bound).observation_statistics(raw,positive,theta)
        self.assertAlmostEqual(actual['evidence'],expected['evidence'])
        self.assertAlmostEqual(actual['root_backward_evidence'],actual['evidence'])
        self.assertEqual(set(actual['posterior']),set(expected['posterior']))
        for w,p in expected['posterior'].items():self.assertAlmostEqual(actual['posterior'][w],p)
        for k in set(actual['mask_counts'])|set(expected['mask_counts']):self.assertAlmostEqual(actual['mask_counts'].get(k,0),expected['mask_counts'].get(k,0))
        for a,b in zip(actual['chosen'],expected['chosen']):self.assertAlmostEqual(a,b)
        return g,actual
    def test_mixed_lengths_same_prefix(self):self.compare([('a',F(1,3)),('aa',F(1,3)),('aaa',F(1,3))],['x'],2,'xx',[log(2),log(.5)])
    def test_literal_marker_collision(self):self.compare([('a',F(1,2)),('aa',F(1,2))],['a'],2,'a',[0,0])
    def test_compound_overlap(self):self.compare([('aa',F(1,2)),('aaa',F(1,2))],['x','xx'],2,'xx',[0]*4)
    def test_wholeword_spelling_tie(self):
        g,s=self.compare([(w,F(1,4)) for w in ['aa','ab','ba','bb']],['x'],2,'x',[0,0]);self.assertEqual(set(s['posterior'].values()),{.25})
    def test_unicode_anchor(self):self.compare([('üa',F(1,2)),('üb',F(1,2))],['x'],1,'üx',[0])
    def test_empty_original(self):
        g,s=self.compare([('',F(1,4)),('a',F(3,4))],['x'],2,'',[0,0]);self.assertEqual(s['evidence'],.25);self.assertEqual(s['mask_counts'],{})
    def test_subprobability_preserved(self):
        g,s=self.compare([('a',F(1,4))],['x'],1,'a',[0]);self.assertEqual(s['evidence'],.125)
    def test_unsupported_not_empty_success(self):
        with self.assertRaises(LatentSupportError):G([('a',1)],['x']).observation_statistics('z',None,[0,0])
    def test_candidate_override_forbidden(self):
        with self.assertRaises(ValueError):G([('a',1)],['x']).observation_statistics('a',[('b',1)],[0,0])
    def test_state_limit(self):
        with self.assertRaises(WildcardInverseLimit):G([('aa',1)],['x'],max_states=1).compile('x')
    def test_edge_limit(self):
        with self.assertRaises(WildcardInverseLimit):G([('aa',1)],['x'],max_edges=1).compile('x')
    def test_duplicate_prior(self):
        with self.assertRaises(ValueError):G([('a',.5),('a',.5)],['x'])
    def test_negative_prior(self):
        with self.assertRaises(ValueError):G([('a',-1)],['x'])
    def test_unnormalized_prior(self):
        with self.assertRaises(ValueError):G([('a',2)],['x'])
    def test_empty_prior(self):
        with self.assertRaises(ValueError):G([],['x'])
    def test_invalid_caps(self):
        with self.assertRaises(ValueError):G([('a',1)],['x'],max_edges=True)
    def test_nonstring_raw(self):
        with self.assertRaises(ValueError):G([('a',1)],['x']).compile(1)
    def test_theta_dimension(self):
        with self.assertRaises(ValueError):G([('a',1)],['x']).observation_statistics('a',None,[0])
    def test_theta_nan(self):
        with self.assertRaises(ValueError):G([('a',1)],['x']).observation_statistics('a',None,[0,float('nan')])
    def test_theta_bound(self):
        with self.assertRaises(ValueError):G([('a',1)],['x']).observation_statistics('a',None,[41,0])
    def test_compilation_cached(self):
        g=G([('a',1)],['x']);self.assertIs(g.compile('a'),g.compile('a'))
    def test_count_rejected(self):
        with self.assertRaises(ValueError):G([('a',1)],['x']).expectation([('a',0)],[0,0])
    def test_dataset_empty(self):
        with self.assertRaises(ValueError):G([('a',1)],['x']).expectation([],[0,0])
    def test_expected_counts_scale(self):
        g=G([('aa',1)],['x']);s=g.observation_statistics('x',None,[0,0]);e=g.expectation([('x',3)],[0,0]);self.assertAlmostEqual(e['chosen'][1],3*s['chosen'][1])
    def test_fit_trace_monotone(self):
        f=G([('a',F(1,2)),('aa',F(1,2))],['x']).fit([('a',4),('x',2),('xx',1)],iterations=3)
        self.assertEqual(len(f['trace']),4);self.assertTrue(all(b['penalized_objective']>=a['penalized_objective']-1e-8 for a,b in zip(f['trace'],f['trace'][1:])))

if __name__=='__main__':unittest.main()
