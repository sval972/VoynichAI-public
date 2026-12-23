import unittest,numpy as np,torch
from tools.E189_pixel_runtime_helpers import configure
from tools.E190_pixel_geometry_helpers import dataset,input_tensor,ARMS
from src.imaging.local_pixel_reader import LocalReader,optimizer,update
from src.imaging.local_pixel_replay import functional,replay_update
from src.imaging.local_pixel_reference import pixel_reference
class Fixtures(unittest.TestCase):
 def test_data(self):
  rows=dataset();self.assertEqual(len(rows),202);self.assertEqual(len({r['id'] for r in rows}),202)
  for role,count in [('FIT',24),('FIT_variable',24),('PROBE_wide',64),('PROBE_variable',64),('EMPTY_white',13),('EMPTY_noise8',13)]:self.assertEqual(sum(r['role']==role for r in rows),count)
 def test_GPU_float32_forward(self):
  configure(torch);r=dataset()[0];m=LocalReader('pixel').cuda();P={k:p.detach().cpu().double().numpy().copy() for k,p in m.named_parameters()};X=input_tensor('pixel',r).detach().cpu().double().numpy();z=m(input_tensor('pixel',r)).detach().cpu().double().numpy();ref=pixel_reference(X,P,r['target']);np.testing.assert_allclose(z,ref['logits'],atol=1e-5,rtol=0)
 def test_CPU_first_updates(self):
  configure(torch)
  for kind in ('coarse','pixel'):
   m=LocalReader(kind);P={k:torch.nn.Parameter(p.detach().clone()) for k,p in m.named_parameters()};a=optimizer(m.parameters());b=optimizer(P.values())
   for row in [dataset()[0],dataset()[174],next(r for r in dataset() if r['role']=='EMPTY_white')]:
    X=input_tensor(kind,row,'cpu');u=update(m,a,X,row['target']);v=replay_update(kind,X,P,b,row['target']);self.assertEqual(u,v)
    for k,p in m.named_parameters():self.assertTrue(torch.equal(p,P[k]));self.assertTrue(torch.equal(a.state[p]['exp_avg'],b.state[P[k]]['exp_avg']));self.assertTrue(torch.equal(a.state[p]['exp_avg_sq'],b.state[P[k]]['exp_avg_sq']))
 def test_GPU_first_updates(self):
  configure(torch)
  for kind in ('coarse','pixel'):
   m=LocalReader(kind).cuda();P={k:torch.nn.Parameter(p.detach().clone()) for k,p in m.named_parameters()};a=optimizer(m.parameters());b=optimizer(P.values())
   for row in [dataset()[0],dataset()[174],next(r for r in dataset() if r['role']=='EMPTY_white')]:
    X=input_tensor(kind,row);u=update(m,a,X,row['target']);v=replay_update(kind,X,P,b,row['target']);self.assertEqual(u,v)
    for k,p in m.named_parameters():self.assertTrue(torch.equal(p,P[k]));self.assertTrue(torch.equal(a.state[p]['exp_avg'],b.state[P[k]]['exp_avg']));self.assertTrue(torch.equal(a.state[p]['exp_avg_sq'],b.state[P[k]]['exp_avg_sq']))
if __name__=='__main__':unittest.main()
