import unittest
import numpy as np,torch
from src.imaging.context_pixel_reader import ContextPixelReader,functional_context
from src.imaging.context_pixel_reference import chain_reference
from src.imaging.local_pixel_reader import ctc_objective
class Fixtures(unittest.TestCase):
 def model(self,c):return ContextPixelReader(c).double()
 def test_parameter_budget(self):self.assertEqual(sum(p.numel() for p in self.model('wide').parameters()),7696)
 def test_initial_states_equal(self):
  a=self.model('near').state_dict();b=self.model('wide').state_dict();self.assertEqual(set(a),set(b));self.assertTrue(all(torch.equal(a[k],b[k]) for k in a))
 def test_geometry(self):
  for c in ('near','wide'):
   for W in (2,8,34,338):self.assertEqual(tuple(self.model(c)(torch.zeros(1,1,32,W,dtype=torch.double)).shape),(W//2,32))
 def test_invalid_configuration(self):
  with self.assertRaises(ValueError):ContextPixelReader('chosen')
 def test_odd_width(self):
  with self.assertRaises(ValueError):self.model('wide')(torch.zeros(1,1,32,9,dtype=torch.double))
 def test_functional_forward(self):
  for c in ('near','wide'):
   m=self.model(c);X=torch.arange(256,dtype=torch.double).reshape(1,1,32,8)/256;self.assertTrue(torch.equal(m(X),functional_context(c,X,dict(m.named_parameters()))))
 def test_direct_full_gradients(self):
  for c in ('near','wide'):
   m=self.model(c);X=torch.tensor(np.random.default_rng(196000).uniform(0,1,(1,1,32,8)),dtype=torch.double,requires_grad=True);value=ctc_objective(m(X),[2,3,2]);value.backward();P={k:v.detach().numpy().copy() for k,v in m.named_parameters()};r=chain_reference(c,X.detach().numpy(),P,[2,3,2]);self.assertLess(abs(float(value.detach())-r['loss']),1e-10);self.assertLess(np.max(np.abs(X.grad.numpy()-r['input_gradient'])),1e-10)
   for k,v in m.named_parameters():self.assertLess(np.max(np.abs(v.grad.numpy()-r['gradients'][k])),1e-10)
 def test_empty_direct(self):
  m=self.model('wide');X=torch.ones(1,1,32,8,dtype=torch.double);P={k:v.detach().numpy().copy() for k,v in m.named_parameters()};self.assertLess(abs(float(ctc_objective(m(X),[]).detach())-chain_reference('wide',X.numpy(),P,[])['loss']),1e-10)
if __name__=='__main__':unittest.main()
