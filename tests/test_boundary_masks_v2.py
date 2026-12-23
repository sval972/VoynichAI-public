import unittest,math,itertools,random
import numpy as np
from src.statistics.boundary_masks import evaluate_mask as old
from src.statistics.boundary_masks_v2 import evaluate_mask as new,partition
from tools.E1120_mask_oracle import evaluate as scalar
from tools.E1120_mask_oracle_v2 import evaluate as independent
from test_boundary_masks import exact
from fractions import Fraction as F
class VectorMaskTests(unittest.TestCase):
    def test_exhaustive_rational_and_both_originals(self):
        for n in range(1,9):
            fractions=[[F(i+j+2,i+j+5) for i in range(n-j)] for j in range(n)];weights=[[math.log(float(p)) for p in r] for r in fractions]
            for k in range(1,n+1):
                z,ps=exact(fractions,k)
                for cuts,p in ps.items():
                    a=new(weights,cuts);self.assertAlmostEqual(a['log_probability'],math.log(float(p)),12)
                    for function in (old,scalar,independent):
                        b=function(weights,cuts)
                        for key in a:np.testing.assert_allclose(a[key],b[key],atol=1e-12,rtol=0)
    def test_fixed_underflow_stress(self):
        for n,k in ((1,1),(64,1),(64,64),(128,20)):
            weights=[[-1000.*(i-j) for i in range(j+1,n+1)] for j in range(n)];cuts=tuple(range(1,k))
            a=new(weights,cuts);b=independent(weights,cuts)
            for key in a:np.testing.assert_allclose(a[key],b[key],atol=1e-8,rtol=0)
            self.assertAlmostEqual(sum(a['marginals']),k-1,7)
    def test_rejections_and_complete_masks(self):
        for k in (0,3):
            with self.assertRaises(ValueError):partition([[0.,0.],[0.]],k)
        for cuts in ((0,),(2,),(1,1)):
            with self.assertRaises(ValueError):new([[0.,0.],[0.]],cuts)
        for n in range(2,9):self.assertAlmostEqual(math.exp(new([[0.]*(n-j) for j in range(n)],tuple(range(1,n)))['log_probability']),1.)
if __name__=='__main__':unittest.main()
