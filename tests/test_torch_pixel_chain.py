import unittest,numpy as np,torch
from src.imaging.pixel_chain_reference import fixture,reference
from src.imaging.torch_pixel_chain import chain
class Fixtures(unittest.TestCase):
 def test_CPU_double_chain(self):
  X,P=fixture();a=reference(X,P);b=chain(X,P);self.assertAlmostEqual(a['loss'],b['loss'],delta=1e-10)
  for k in ('conv','logits','input_gradient'):np.testing.assert_allclose(a[k],b[k],atol=1e-10,rtol=0)
  for k in P:np.testing.assert_allclose(a['gradients'][k],b['gradients'][k],atol=1e-10,rtol=0)
 def test_CPU_double_empty(self):
  X,P=fixture();a=reference(X,P,());b=chain(X,P,());self.assertAlmostEqual(a['loss'],b['loss'],delta=1e-10)
  for k in P:np.testing.assert_allclose(a['gradients'][k],b['gradients'][k],atol=1e-10,rtol=0)
if __name__=='__main__':unittest.main()
