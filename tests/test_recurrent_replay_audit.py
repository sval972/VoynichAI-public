import unittest,math
import numpy as np
from src.imaging.bidirectional_ctc32 import initialize_bidirectional32,objective_bidirectional32
from src.imaging.recurrent_replay_audit import replay_objective
from src.imaging.nonlinear_ctc import JointAdam

class RecurrentReplayTests(unittest.TestCase):
 def example(self,T):
  X=np.random.default_rng(17781).normal(0,.2,(T,5));X[:,-1]=1;return X,initialize_bidirectional32(5,3,17782)
 def test_bitwise_objective_and_all_gradients(self):
  X,P=self.example(7)
  for target in ([],[30],[31,31],[30,31,30]):
   a,G=objective_bidirectional32(X,P,target);b,H,log=replay_objective(X,P,target);self.assertEqual(a,b)
   for k in G:np.testing.assert_array_equal(G[k],H[k])
 def test_long_case_bitwise(self):
  X,P=self.example(512);a,G=objective_bidirectional32(X,P,[]);b,H,log=replay_objective(X,P,[]);self.assertEqual(a,b)
  for k in G:np.testing.assert_array_equal(G[k],H[k])
 def test_independent_adam_replay_with_clipping(self):
  X,P=self.example(7);Q={k:v.copy() for k,v in P.items()};opt=JointAdam(P);m={k:np.zeros_like(v) for k,v in Q.items()};v={k:np.zeros_like(a) for k,a in Q.items()}
  for step,target in enumerate(([30],[],[31,31]),1):
   G=objective_bidirectional32(X,P,target)[1];G={k:a*100 for k,a in G.items()};opt.update(P,G);H={k:a*100 for k,a in replay_objective(X,Q,target)[1].items()};norm=math.sqrt(sum(float(np.sum(a*a)) for a in H.values()));self.assertGreater(norm,5);H={k:a*(5/norm) for k,a in H.items()}
   for k,g in H.items():m[k]=.9*m[k]+.1*g;v[k]=.999*v[k]+.001*g*g;Q[k]-=.01*(m[k]/(1-.9**step))/(np.sqrt(v[k]/(1-.999**step))+1e-8);np.testing.assert_array_equal(P[k],Q[k]);np.testing.assert_array_equal(opt.m[k],m[k]);np.testing.assert_array_equal(opt.v[k],v[k])
 def test_no_mutation(self):
  X,P=self.example(7);before={k:v.copy() for k,v in P.items()};old=X.copy();replay_objective(X,P,[30,31,30]);np.testing.assert_array_equal(old,X)
  for k in P:np.testing.assert_array_equal(before[k],P[k])

if __name__=='__main__':unittest.main()
