import unittest,numpy as np,torch
from tools.E189_pixel_runtime_helpers import configure
from src.imaging.local_pixel_reader import LocalReader,optimizer,update
from src.imaging.local_pixel_replay import replay_update,functional
from src.imaging.pixel_fit_geometry import reading_features,pixel_input
class Fixtures(unittest.TestCase):
 def row(self,T):
  a=np.random.default_rng(191003+T).integers(0,256,(32,2*T),dtype=np.uint8);return a,reading_features(a)
 def test_CPU_long_finite(self):
  configure(torch);a,X=self.row(169)
  for kind in ('coarse','pixel'):
   m=LocalReader(kind,191003);t=torch.tensor(pixel_input(a) if kind=='pixel' else X,dtype=torch.float32);value,norm=update(m,optimizer(m.parameters()),t,[1+k%31 for k in range(39)]);self.assertTrue(np.isfinite(value));self.assertTrue(np.isfinite(norm))
 def test_GPU_contiguous_replay(self):
  configure(torch)
  for kind in ('coarse','pixel'):
   m=LocalReader(kind,191003).cuda();P={k:torch.nn.Parameter(p.detach().clone()) for k,p in m.named_parameters()};a=optimizer(m.parameters());b=optimizer(P.values())
   for T,L in ((21,4),(141,39),(169,39)):
    r,X=self.row(T);t=torch.tensor(pixel_input(r) if kind=='pixel' else X,dtype=torch.float32,device='cuda');self.assertTrue(t.is_contiguous());target=[1+k%31 for k in range(L)];u=update(m,a,t,target);v=replay_update(kind,t,P,b,target);self.assertEqual(u,v)
    for k,p in m.named_parameters():self.assertTrue(torch.equal(p,P[k]));self.assertTrue(torch.equal(a.state[p]['exp_avg'],b.state[P[k]]['exp_avg']));self.assertTrue(torch.equal(a.state[p]['exp_avg_sq'],b.state[P[k]]['exp_avg_sq']))
 def test_direct_input_layout(self):
  a,X=self.row(21);self.assertTrue(X.flags.c_contiguous);self.assertTrue(pixel_input(a).flags.c_contiguous);self.assertEqual(pixel_input(a).shape,(1,1,32,42))
 def test_fixed_initial_pairs(self):
  for kind in ('coarse','pixel'):
   a=LocalReader(kind,191003);b=LocalReader(kind,191003)
   for p,q in zip(a.parameters(),b.parameters()):self.assertTrue(torch.equal(p,q))
if __name__=='__main__':unittest.main()
