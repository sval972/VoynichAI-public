import unittest,numpy as np
from src.imaging.pixel_chain_reference import fixture,reference,convolution
class Fixtures(unittest.TestCase):
 def test_shapes_finite(self):
  X,P=fixture();z=reference(X,P);self.assertEqual(z['logits'].shape,(3,32));self.assertEqual(z['input_gradient'].shape,X.shape)
  for k,g in z['gradients'].items():self.assertEqual(g.shape,P[k].shape);self.assertTrue(np.isfinite(g).all())
 def test_constant_bias_conv(self):
  X,P=fixture();P['kernel'][:]=0;z=convolution(X,P)
  for c in range(2):np.testing.assert_array_equal(z[0,c],np.full((4,3),P['conv_bias'][c]))
 def test_parameter_derivatives(self):
  X,P=fixture();z=reference(X,P);eps=1e-5
  for k,index in [('kernel',(0,0,0,0)),('kernel',(1,0,1,2)),('conv_bias',(1,)),('linear',(0,2)),('linear',(6,0)),('linear_bias',(31,))]:
   a={q:v.copy() for q,v in P.items()};b={q:v.copy() for q,v in P.items()};a[k][index]+=eps;b[k][index]-=eps;d=(reference(X,a)['loss']-reference(X,b)['loss'])/(2*eps);self.assertAlmostEqual(d,z['gradients'][k][index],delta=1e-8)
 def test_input_derivatives(self):
  X,P=fixture();z=reference(X,P);eps=1e-5
  for index in [(0,0,0,0),(0,0,3,5),(0,0,1,2)]:
   a=X.copy();b=X.copy();a[index]+=eps;b[index]-=eps;d=(reference(a,P)['loss']-reference(b,P)['loss'])/(2*eps);self.assertAlmostEqual(d,z['input_gradient'][index],delta=1e-8)
 def test_empty_chain(self):
  X,P=fixture();z=reference(X,P,());self.assertTrue(np.isfinite(z['loss']));self.assertEqual(z['logits'].shape,(3,32))
if __name__=='__main__':unittest.main()
