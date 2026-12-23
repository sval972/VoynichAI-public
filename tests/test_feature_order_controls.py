import unittest
import numpy as np
from src.imaging.feature_order_controls import feature_control
class FeatureOrderTests(unittest.TestCase):
 def X(self):return np.column_stack([np.arange(7),np.arange(7)**2,np.ones(7)])
 def test_reverse_exact_bag(self):
  X=self.X();Y,o=feature_control(X,'reverse',0);self.assertEqual(o,[6,5,4,3,2,1,0]);np.testing.assert_array_equal(Y,X[::-1]);np.testing.assert_array_equal(X,self.X())
 def test_positive_rotation(self):
  X=self.X();Y,o=feature_control(X,'rotate',0);self.assertEqual(o,[4,5,6,0,1,2,3]);np.testing.assert_array_equal(Y,X[o])
 def test_permutation_bag_all_draws(self):
  X=self.X()
  for d in range(20):
   Y,o=feature_control(X,'permutation',11,d);self.assertEqual(sorted(o),list(range(7)));np.testing.assert_array_equal(Y,X[o]);np.testing.assert_array_equal(X,self.X())
 def test_deterministic(self):
  a,o=feature_control(self.X(),'permutation',11,5);b,p=feature_control(self.X(),'permutation',11,5);self.assertEqual(o,p);np.testing.assert_array_equal(a,b)
 def test_mean_preserves_mean_bias(self):
  X=self.X();Y,o=feature_control(X,'mean',0);self.assertIsNone(o);np.testing.assert_array_equal(Y,np.repeat(X.mean(axis=0)[None,:],7,axis=0));np.testing.assert_array_equal(Y[:,-1],1)
 def test_one_row(self):
  X=np.array([[3.,1]])
  for kind in ('original','reverse','rotate','mean','permutation'):np.testing.assert_array_equal(feature_control(X,kind,0,0)[0],X)
 def test_invalid_input(self):
  for X in (np.zeros((0,3)),np.zeros((3,3)),np.array([[np.nan,1]])):
   with self.assertRaises(ValueError):feature_control(X,'reverse',0)
  with self.assertRaises(ValueError):feature_control(self.X(),'permutation',0,20)
if __name__=='__main__':unittest.main()
