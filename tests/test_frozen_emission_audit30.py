import itertools, math, unittest
import numpy as np
from src.imaging.frozen_emission_audit30 import emission_audit
from tools.source2_verification_helpers import graph_probability

class FrozenEmissionAuditTests(unittest.TestCase):
    def test_exhaustive_argmax_collapse(self):
        for path in itertools.product(range(3), repeat=5):
            a=np.full((5,30),-20.);a[np.arange(5),path]=2.
            z=emission_audit(a)
            expected=[int(k) for k,g in itertools.groupby(path) if k]
            self.assertEqual(z['greedy_labels'],expected)
            self.assertEqual(z['collapsed_length'],len(expected))

    def test_blank_tie_has_no_greedy_text(self):
        z=emission_audit(np.zeros((4,30)))
        self.assertTrue(z['all_frames_argmax_blank'])
        self.assertEqual(z['minimum_blank_minus_best_other'],0.)
        self.assertAlmostEqual(z['maximum_singleton_log_ratio'],math.log(10),places=12)

    def test_blank_argmax_can_favor_text(self):
        a=np.full((4,30),-1000.);a[:,0]=math.log(.8);a[:,1]=math.log(.2)
        z=emission_audit(a)
        self.assertTrue(z['all_frames_argmax_blank']);self.assertEqual(z['positive_singleton_labels'],[1])
        self.assertAlmostEqual(math.exp(z['maximum_singleton_log_ratio']),1.22265625,places=12)

    def test_graph_singletons(self):
        for T in (1,7,40):
            a=np.random.default_rng(173000+T).normal(size=(T,30));z=emission_audit(a);empty=graph_probability(a,[])
            self.assertAlmostEqual(z['empty_log_probability'],empty,places=11)
            np.testing.assert_allclose(z['singleton_log_ratios'],[graph_probability(a,[k])-empty for k in range(1,30)],atol=1e-10,rtol=1e-10)

    def test_repeated_letter_separated_by_blank(self):
        a=np.full((5,30),-3.);a[np.arange(5),[2,2,0,2,2]]=3.;z=emission_audit(a)
        self.assertEqual(z['greedy_labels'],[2,2]);self.assertEqual(z['nonblank_argmax_frames'],4);self.assertEqual(z['adjacent_equal_nonblank_pairs'],2)

    def test_additive_row_invariance(self):
        a=np.random.default_rng(173003).normal(size=(20,30));z=emission_audit(a);b=emission_audit(a+np.arange(20)[:,None])
        self.assertEqual(z['greedy_labels'],b['greedy_labels']);np.testing.assert_allclose(z['singleton_log_ratios'],b['singleton_log_ratios'],atol=1e-11)
        self.assertAlmostEqual(z['empty_log_probability'],b['empty_log_probability'],places=10)

    def test_extreme_finite_scores(self):
        a=np.full((512,30),-10000.);a[:,0]=10000.;z=emission_audit(a)
        self.assertTrue(np.isfinite(z['singleton_log_ratios']).all());self.assertEqual(z['empty_log_probability'],0.)

    def test_dimension_contract(self):
        for a in (np.zeros((0,30)),np.zeros((513,30)),np.zeros((2,29)),np.zeros((2,32)),np.zeros(30)):
            with self.assertRaises(ValueError):emission_audit(a)

    def test_invalid_values(self):
        for value in (np.nan,np.inf,10001.):
            a=np.zeros((3,30));a[1,2]=value
            with self.assertRaises(ValueError):emission_audit(a)

    def test_no_mutation(self):
        a=np.random.default_rng(5).normal(size=(4,30));old=a.copy();emission_audit(a);np.testing.assert_array_equal(a,old)

if __name__=='__main__':unittest.main()
