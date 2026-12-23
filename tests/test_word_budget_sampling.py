import unittest,math,itertools
import numpy as np
from src.statistics.word_budget_sampling import ConditionalWordSampler,fixture_arrays,draw_k,BudgetCensor
class WordBudgetSamplingTests(unittest.TestCase):
    def test_independent_backward_neumann_complete_replay(self):
        from src.statistics.continuous_line import ContinuousLine
        from tools.E1131_sampling_oracle import SamplingOracle
        law=ContinuousLine(['ab ba a','b a bb','a b ab'],('a','b'));snap=law.lm.snapshot();s=ConditionalWordSampler(snap);o=SamplingOracle(snap)
        r=np.random.Generator(np.random.PCG64(23));rr=np.random.Generator(np.random.PCG64(23))
        for k in (1,3,12):
            for _ in range(20):
                x=s.sample(r,k);y=o.sample(rr,k);self.assertEqual(x['line'],y['line']);self.assertAlmostEqual(x['conditional_log_probability'],y['conditional_log_probability'],places=10);self.assertAlmostEqual(x['conditional_log_probability'],o.direct(x['line'],k),places=10)
    def test_analytic_count_and_harmonic_all_states(self):
        s=fixture_arrays();s.ensure(20)
        for k in range(1,21):
            self.assertAlmostEqual(s.word_log(k),math.log(.25)+(k-1)*math.log(.75),places=12)
            for a in range(4):
                for b in range(2):self.assertAlmostEqual(sum(s.row_weights(k,a,b)),s.hs[k][a,b],places=12)
    def test_all_tiny_paths_density_identity(self):
        s=fixture_arrays()
        for n in range(1,5):
            for letters in itertools.product('ab',repeat=n):
                for cuts in itertools.product((0,1),repeat=n-1):
                    line=letters[0]+''.join((' ' if c else '')+u for c,u in zip(cuts,letters[1:]));k=1+sum(cuts)
                    expected=k*math.log(.4)+(n-k)*math.log(.6)-n*math.log(2)
                    self.assertAlmostEqual(s.log_probability(line,k),expected,places=12)
    def test_samples_valid_and_telescoping_replay(self):
        s=fixture_arrays();r=np.random.Generator(np.random.PCG64(1131));outputs=[]
        for k in (1,2,3,10,25):
            for _ in range(50):
                x=s.sample(r,k);self.assertEqual(len(x['line'].split(' ')),k);self.assertNotIn('  ',x['line']);self.assertAlmostEqual(x['conditional_log_probability'],s.log_probability(x['line'],k),places=10);outputs.append(x)
        t=fixture_arrays();r=np.random.Generator(np.random.PCG64(1131));self.assertEqual(outputs,[t.sample(r,k) for k in (1,2,3,10,25) for _ in range(50)])
    def test_censors_no_redraw(self):
        s=fixture_arrays();r=np.random.Generator(np.random.PCG64(1))
        with self.assertRaises(BudgetCensor):s.sample(r,257)
        with self.assertRaises(BudgetCensor) as e:s.sample(r,20,cap=2)
        self.assertEqual(e.exception.stage,'event_cap');self.assertTrue(e.exception.prefix)
    def test_gamma_poisson_singleline_and_shared_moments(self):
        r=np.random.Generator(np.random.PCG64(11));x=np.array([draw_k(r,8.)[1]-3 for _ in range(40000)])
        self.assertLess(abs(float(x.mean())-8),.15);self.assertLess(abs(float(x.var())-40),1.5)
        r=np.random.Generator(np.random.PCG64(12));lam=r.gamma(2.,4.,size=40000);a=r.poisson(lam);b=r.poisson(lam)
        self.assertLess(abs(float(np.cov(a,b)[0,1])-32),1.5)
    def test_nonconstant_real_snapshot_and_direct_probability(self):
        from src.statistics.continuous_line import ContinuousLine
        from src.statistics.eligible_line import FrozenRows
        from src.statistics.productive_q_words import START,EOS
        law=ContinuousLine(['ab ba a','b a bb','a b ab'],('a','b'));s=ConditionalWordSampler(law.lm.snapshot());r=np.random.Generator(np.random.PCG64(77));s.ensure(12)
        for k in (1,3,12):
            for _ in range(20):
                x=s.sample(r,k);self.assertAlmostEqual(x['conditional_log_probability'],law.log_probability(x['line'])-s.word_log(k),places=10)
if __name__=='__main__':unittest.main()
