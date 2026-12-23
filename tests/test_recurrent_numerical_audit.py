import unittest
import numpy as np
from src.imaging.recurrent_numerical_audit import graph_loss_gradient,scalar_forward,scalar_backward,exhaustive_log_probability
from src.imaging.bidirectional_ctc32 import initialize_bidirectional32,forward_bidirectional32,backward_bidirectional32

class RecurrentNumericalAuditTests(unittest.TestCase):
 def test_full_graph_against_exhaustive(self):
  a=np.random.default_rng(17677).normal(0,.1,(3,32))
  for target in ([],[30],[31,31],[30,31,30]):self.assertAlmostEqual(graph_loss_gradient(a,target)[0],-exhaustive_log_probability(a,target),places=12)
 def test_graph_logit_derivatives(self):
  a=np.random.default_rng(17677).normal(0,.1,(4,32));eps=1e-5
  for target in ([],[31,31]):
   loss,g=graph_loss_gradient(a,target)
   for t,c in ((0,0),(1,31),(2,30),(3,31)):
    plus=a.copy();minus=a.copy();plus[t,c]+=eps;minus[t,c]-=eps;self.assertAlmostEqual(g[t,c],(graph_loss_gradient(plus,target)[0]-graph_loss_gradient(minus,target)[0])/(2*eps),delta=1e-8)
 def test_scalar_forward(self):
  X=np.random.default_rng(1).normal(size=(7,5));X[:,-1]=1;P=initialize_bidirectional32(5,3,2);np.testing.assert_allclose(scalar_forward(X,P)[0],forward_bidirectional32(X,P)[0],atol=1e-12,rtol=1e-12)
 def test_scalar_full_gradients(self):
  X=np.random.default_rng(1).normal(size=(7,5));X[:,-1]=1;P=initialize_bidirectional32(5,3,2);g=np.random.default_rng(4).normal(size=(7,32));first,dx=scalar_backward(g,scalar_forward(X,P)[1],P);second,dy=backward_bidirectional32(g,forward_bidirectional32(X,P)[1],P)
  for k in first:np.testing.assert_allclose(first[k],second[k],atol=1e-12,rtol=1e-12)
  np.testing.assert_allclose(dx,dy,atol=1e-12,rtol=1e-12)
 def test_infeasible_target(self):
  with self.assertRaises(ValueError):graph_loss_gradient(np.zeros((2,32)),[31,31])

if __name__=='__main__':unittest.main()
