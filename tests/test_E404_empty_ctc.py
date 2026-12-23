import unittest,numpy as np
from src.imaging.ctc_numpy import loss_gradient
class Tests(unittest.TestCase):
    def test_analytic_empty_target(self):
        a=np.array([[1.,2.,3.],[-2.,1.,0.],[4.,1.,-1.]]);m=a.max(1,keepdims=True);p=np.exp(a-m);p/=p.sum(1,keepdims=True);expected=p.copy();expected[:,0]-=1
        value,g=loss_gradient(a,[]);self.assertAlmostEqual(value,float(-np.log(p[:,0]).sum()),places=12);self.assertLess(float(np.max(np.abs(g-expected))),1e-12)
if __name__=='__main__':unittest.main()
