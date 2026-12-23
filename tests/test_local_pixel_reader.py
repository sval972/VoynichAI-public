import unittest,numpy as np,torch
from src.imaging.local_pixel_reader import LocalReader,pixels,ctc_objective,feasible,optimizer
from src.imaging.local_pixel_reference import pixel_reference
from src.imaging.synthetic_symbol_lines import render_symbols
from src.imaging.export_ctc32 import objective32
class Fixtures(unittest.TestCase):
 def test_counts(self):
  self.assertEqual(sum(p.numel() for p in LocalReader('pixel').parameters()),7696);self.assertEqual(sum(p.numel() for p in LocalReader('coarse').parameters()),7697)
 def test_geometry(self):
  for mode in ('wide','variable'):
   r,X,_=render_symbols((2,2,3),mode);self.assertEqual(LocalReader('pixel')(torch.tensor(pixels(r),dtype=torch.float32)).shape,(len(X),32))
 def test_pixel_full_derivative(self):
  r,_,_=render_symbols((2,2));a=pixels(r);m=LocalReader('pixel').double();x=torch.tensor(a,dtype=torch.float64,requires_grad=True);P={k:v.detach().numpy().copy() for k,v in m.named_parameters()};z=pixel_reference(a,P,[2,2]);logits=m(x);loss=ctc_objective(logits,[2,2]);loss.backward();self.assertAlmostEqual(float(loss.detach()),z['loss'],delta=1e-10);np.testing.assert_allclose(logits.detach().numpy(),z['logits'],atol=1e-10,rtol=0);np.testing.assert_allclose(x.grad.numpy(),z['input_gradient'],atol=1e-10,rtol=0)
  for k,p in m.named_parameters():np.testing.assert_allclose(p.grad.numpy(),z['gradients'][k],atol=1e-10,rtol=0)
 def test_pixel_reference_finite_derivative(self):
  r,_,_=render_symbols((2,3));X=pixels(r);m=LocalReader('pixel').double();P={k:v.detach().numpy().copy() for k,v in m.named_parameters()};z=pixel_reference(X,P,[2,3]);eps=1e-5
  for k,i in [('conv1.weight',(0,0,1,1)),('conv2.bias',(1,)),('conv3.weight',(2,1,0,2)),('head.weight',(2,3))]:
   a={q:v.copy() for q,v in P.items()};b={q:v.copy() for q,v in P.items()};a[k][i]+=eps;b[k][i]-=eps;self.assertAlmostEqual((pixel_reference(X,a,[2,3])['loss']-pixel_reference(X,b,[2,3])['loss'])/(2*eps),z['gradients'][k][i],delta=1e-8)
 def test_coarse_derivatives(self):
  _,X,_=render_symbols((2,3));m=LocalReader('coarse').double();z=m(torch.tensor(X,dtype=torch.float64));loss=ctc_objective(z,[2,3]);loss.backward();P=dict(W1=m.input.weight.detach().numpy().T.copy(),W2=np.vstack([m.head.weight.detach().numpy().T,m.head.bias.detach().numpy()]));value,G=objective32(X,P,[2,3]);self.assertAlmostEqual(float(loss.detach()),value,delta=1e-10);np.testing.assert_allclose(m.input.weight.grad.numpy().T,G['W1'],atol=1e-10,rtol=0);np.testing.assert_allclose(m.head.weight.grad.numpy().T,G['W2'][:-1],atol=1e-10,rtol=0)
 def test_initialization_pair(self):
  for kind in ('pixel','coarse'):
   a=LocalReader(kind);b=LocalReader(kind)
   for p,q in zip(a.parameters(),b.parameters()):self.assertTrue(torch.equal(p,q))
 def test_white_empty(self):
  for kind in ('pixel','coarse'):
   r,X,_=render_symbols(());m=LocalReader(kind).double();x=torch.tensor(pixels(r) if kind=='pixel' else X,dtype=torch.float64);value=ctc_objective(m(x),[]);self.assertTrue(torch.isfinite(value))
 def test_feasibility(self):
  with self.assertRaises(ValueError):feasible(2,[2,2])
  with self.assertRaises(ValueError):feasible(3,[0])
  self.assertEqual(feasible(3,[2,2]),[2,2])
 def test_Adam_scalar(self):
  p=torch.nn.Parameter(torch.tensor([.25],dtype=torch.float64));opt=optimizer([p]);p.grad=torch.tensor([.5],dtype=torch.float64);opt.step();self.assertAlmostEqual(float(p.detach()),.25-.001*.5/(.5+1e-8),delta=1e-12)
if __name__=='__main__':unittest.main()
