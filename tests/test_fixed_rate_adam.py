import unittest
import numpy as np
from src.imaging.fixed_rate_adam import FixedRateAdam
from src.imaging.nonlinear_ctc import JointAdam
class FixedRateAdamTests(unittest.TestCase):
 def test_original_rate_bit_exact(self):
  a={'x':np.array([1.,-2.,3.])};b={k:v.copy() for k,v in a.items()};u=FixedRateAdam(a,.01);v=JointAdam(b)
  for i in range(6):
   g={'x':np.array([.2*(i+1),-.1,8.])};self.assertEqual(u.update(a,g),v.update(b,g));self.assertTrue(np.array_equal(a['x'],b['x']));self.assertTrue(np.array_equal(u.m['x'],v.m['x']));self.assertTrue(np.array_equal(u.v['x'],v.v['x']))
 def test_one_step_rate(self):
  p={'x':np.zeros(1)};u=FixedRateAdam(p,.001);u.update(p,{'x':np.ones(1)});self.assertAlmostEqual(p['x'][0],-.001/(1+1e-8),14)
 def test_zero_gradient(self):
  p={'x':np.ones(1)};u=FixedRateAdam(p,.01);u.update(p,{'x':np.zeros(1)});self.assertEqual(p['x'][0],1.)
 def test_invalid_rates(self):
  for rate in (0,.1,None):
   with self.assertRaises(ValueError):FixedRateAdam({'x':np.ones(1)},rate)
 def test_nonfinite_gradient(self):
  p={'x':np.ones(1)};u=FixedRateAdam(p,.01)
  with self.assertRaises(ValueError):u.update(p,{'x':np.array([np.nan])})
if __name__=='__main__':unittest.main()
