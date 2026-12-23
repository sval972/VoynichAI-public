import unittest,math
import numpy as np
from src.imaging.nonlinear_ctc import initialize,forward,objective_gradients,JointAdam
from src.imaging.ctc_numpy import loss_gradient
class NonlinearTests(unittest.TestCase):
 def test_init_dimensions_zero_bias(self):p=initialize();self.assertEqual(p['W1'].shape,(41,64));self.assertEqual(p['W2'].shape,(65,30));self.assertTrue(np.all(p['W1'][-1]==0));self.assertTrue(np.all(p['W2'][-1]==0))
 def test_init_deterministic(self):a=initialize(3,4,3);b=initialize(3,4,3);np.testing.assert_array_equal(a['W1'],b['W1']);np.testing.assert_array_equal(a['W2'],b['W2'])
 def test_forward_manual(self):
  X=np.array([[.2,.3,1],[.4,-.2,1]]);p=initialize(3,4,3);logits,h,e=forward(X,p);np.testing.assert_allclose(h,np.tanh(X@p['W1']));np.testing.assert_allclose(logits,np.column_stack([h,np.ones(2)])@p['W2'])
 def test_empty_objective_per_time(self):
  X=np.array([[.2,.3,1],[.4,-.2,1],[0,0,1]]);p=initialize(3,4,3);loss,g=objective_gradients(X,p,[]);raw,_=loss_gradient(forward(X,p)[0],[]);self.assertAlmostEqual(loss,raw/3)
 def test_positive_objective_per_target(self):
  X=np.array([[.2,.3,1],[.4,-.2,1],[0,0,1]]);p=initialize(3,4,3);loss,g=objective_gradients(X,p,[1,2]);raw,_=loss_gradient(forward(X,p)[0],[1,2]);self.assertAlmostEqual(loss,raw/2)
 def test_chain_derivative(self):
  X=np.array([[.2,.3,1],[.4,-.2,1],[.1,.2,1]]);p=initialize(3,2,3);loss,g=objective_gradients(X,p,[1])
  for key in p:
   for index in np.ndindex(p[key].shape):
    a={k:v.copy() for k,v in p.items()};b={k:v.copy() for k,v in p.items()};a[key][index]+=1e-5;b[key][index]-=1e-5;d=(objective_gradients(X,a,[1])[0]-objective_gradients(X,b,[1])[0])/(2e-5);self.assertAlmostEqual(d,g[key][index],places=7)
 def test_joint_first_step(self):
  p=dict(W1=np.zeros((1,2)),W2=np.zeros((2,1)));g=dict(W1=np.array([[1.,-2]]),W2=np.array([[0.],[3.]]));opt=JointAdam(p);opt.update(p,g)
  for k in p:np.testing.assert_allclose(p[k],-.01*g[k]/(np.abs(g[k])+1e-8))
  self.assertEqual(opt.steps,1)
 def test_global_clip_shared(self):
  p=dict(W1=np.zeros((1,1)),W2=np.zeros((1,1)));opt=JointAdam(p);opt.update(p,dict(W1=np.array([[6.]]),W2=np.array([[8.]])));self.assertAlmostEqual(opt.m['W1'][0,0],.3);self.assertAlmostEqual(opt.m['W2'][0,0],.4)
 def test_no_gradient_mutation(self):
  p=dict(W1=np.zeros((1,1)),W2=np.zeros((1,1)));g=dict(W1=np.array([[6.]]),W2=np.array([[8.]]));JointAdam(p).update(p,g);self.assertEqual(g['W1'][0,0],6)
 def test_invalid_bias(self):
  with self.assertRaises(ValueError):forward(np.zeros((3,3)),initialize(3,4,3))
 def test_invalid_shape_caps(self):
  with self.assertRaises(ValueError):initialize(41,129,30)
  with self.assertRaises(ValueError):forward(np.ones((2,4)),initialize(3,4,3))
 def test_extreme_finite(self):
  X=np.array([[1000.,-1000,1],[-1000,1000,1]]);loss,g=objective_gradients(X,initialize(3,4,3),[1]);self.assertTrue(math.isfinite(loss));self.assertTrue(all(np.all(np.isfinite(v)) for v in g.values()))
if __name__=='__main__':unittest.main()
