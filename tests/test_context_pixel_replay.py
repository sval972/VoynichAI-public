import unittest
import numpy as np
import torch
from src.imaging.context_pixel_reader import ContextPixelReader
from src.imaging.context_pixel_replay import replay_context_update,seed_parameters
from src.imaging.local_pixel_reader import optimizer,update
class Replay(unittest.TestCase):
 def test_full_CPU_double_updates(self):
  torch.set_num_threads(1)
  for context in ('near','wide'):
   M=ContextPixelReader(context,190003).double();P={k:torch.nn.Parameter(torch.tensor(v,dtype=torch.float64)) for k,v in seed_parameters().items()};A=optimizer(M.parameters());B=optimizer(P.values())
   for k,v in M.named_parameters():np.testing.assert_array_equal(v.detach().numpy(),P[k].detach().numpy())
   X=torch.tensor(np.random.default_rng(197001).uniform(0,1,(1,1,32,34)),dtype=torch.float64)
   for target in ([2,3,3,4],[]):
    a=update(M,A,X,target);b=replay_context_update(context,X,P,B,target);self.assertEqual(a,b)
    for k,v in M.named_parameters():
     np.testing.assert_array_equal(v.detach().numpy(),P[k].detach().numpy())
     for key in ('exp_avg','exp_avg_sq'):np.testing.assert_array_equal(A.state[v][key].numpy(),B.state[P[k]][key].numpy())
 def test_no_infeasible_silent_erasure(self):
  P={k:torch.nn.Parameter(torch.tensor(v)) for k,v in seed_parameters().items()};A=optimizer(P.values());X=torch.zeros((1,1,32,4))
  for target in ([2,2],[0],[32]):
   with self.assertRaises(ValueError):replay_context_update('wide',X,P,A,target)
