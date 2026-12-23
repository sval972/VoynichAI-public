import itertools
import math
import unittest
import numpy as np
from src.imaging.singleton_ctc import singleton_log_ratios, uniform_gap_bound
from tools.source2_verification_helpers import graph_probability

class SingletonCTCTests(unittest.TestCase):
    def test_exhaustive_path_products(self):
        for T,C in itertools.product(range(1,6),(2,3)):
            a=np.random.default_rng(164000+10*T+C).normal(0,2,(T,C))
            p=np.exp(a-a.max(axis=1,keepdims=True));p/=p.sum(axis=1,keepdims=True)
            empty=float(np.prod(p[:,0]));sums=np.zeros(C-1)
            for path in itertools.product(range(C),repeat=T):
                labels=[k for k,g in itertools.groupby(path) if k!=0]
                if len(labels)==1:sums[labels[0]-1]+=math.prod(p[t,k] for t,k in enumerate(path))
            np.testing.assert_allclose(singleton_log_ratios(a),np.log(sums/empty),rtol=1e-12,atol=1e-12)

    def test_graph_difference(self):
        for T,C in ((1,30),(17,7),(512,3)):
            a=np.random.default_rng(T).normal(size=(T,C));empty=graph_probability(a,[])
            expect=[graph_probability(a,[k])-empty for k in range(1,C)]
            np.testing.assert_allclose(singleton_log_ratios(a),expect,rtol=1e-11,atol=1e-11)

    def test_four_strict_blank_positions_favor_one_label(self):
        a=np.tile(np.log([.8,.2]),(4,1));r=singleton_log_ratios(a)[0]
        self.assertTrue(np.all(a.argmax(axis=1)==0));self.assertGreater(r,0)
        self.assertAlmostEqual(math.exp(r),1.22265625,places=12)

    def test_interval_sum(self):
        a=np.array([[1.,.5,-.7],[2.,.8,.4],[.3,-.2,-1.]])
        for k,r in enumerate(singleton_log_ratios(a),1):
            expected=sum(math.exp(sum(a[t,k]-a[t,0] for t in range(i,j+1))) for i in range(len(a)) for j in range(i,len(a)))
            self.assertAlmostEqual(math.exp(r),expected,places=12)

    def test_additive_row_invariance(self):
        a=np.random.default_rng(2).normal(size=(40,30));shift=np.arange(40)[:,None]
        np.testing.assert_allclose(singleton_log_ratios(a),singleton_log_ratios(a+shift),rtol=1e-12,atol=1e-12)

    def test_uniform_bound_equality(self):
        for T,gap in itertools.product((1,4,40,320,512),(0.,.5,2.,10.,20000.)):
            a=np.tile([0.,-gap],(T,1))
            # bounded logits are capped at10000; the analytic gap bound allows20000.
            if gap<=10000:self.assertAlmostEqual(uniform_gap_bound(T,gap),singleton_log_ratios(a)[0],places=11)
            expected=np.logaddexp.reduce([math.log(T-l+1)-gap*l for l in range(1,T+1)])
            self.assertAlmostEqual(uniform_gap_bound(T,gap),expected,places=10)

    def test_uniform_upper_bound(self):
        a=np.random.default_rng(4).uniform(-8,-.5,(320,6));a[:,0]=0
        for k,r in enumerate(singleton_log_ratios(a),1):
            self.assertLessEqual(r,uniform_gap_bound(len(a),float(np.min(a[:,0]-a[:,k])))+1e-12)

    def test_extreme_stability(self):
        a=np.array([[1000.,-1000.,1000.],[-1000.,1000.,-1000.]])
        self.assertTrue(np.isfinite(singleton_log_ratios(a)).all())

    def test_blank_only(self):
        self.assertEqual(singleton_log_ratios(np.ones((4,1))).shape,(0,))

    def test_one_frame(self):
        a=np.array([[2.,-.4,.3]])
        np.testing.assert_array_equal(singleton_log_ratios(a),a[0,1:]-a[0,0])

    def test_no_mutation(self):
        a=np.ones((5,3));old=a.copy();singleton_log_ratios(a)
        np.testing.assert_array_equal(a,old)

    def test_bad_bound(self):
        for t in (0,513,1.5):
            with self.assertRaises(ValueError):uniform_gap_bound(t,1)
        for gap in (-1,np.nan,20001,[1]):
            with self.assertRaises(ValueError):uniform_gap_bound(4,gap)

if __name__=='__main__':unittest.main()
