import unittest
import numpy as np
from src.statistics.folio_confounds import joint_information,association,support,generate

class FolioConfoundTests(unittest.TestCase):
 def test_perfect_and_independent_information(self):
  self.assertAlmostEqual(joint_information([[1,0],[0,1]]),1);self.assertEqual(joint_information([[1,1],[1,1]]),0)
 def test_degenerate_category(self):self.assertEqual(joint_information([[3,7],[0,0]]),0);self.assertEqual(joint_information([[0,0],[0,0]]),0)
 def test_exact_confounding(self):
  hist=np.asarray([[10,0],[10,0],[0,10],[0,10]]);hand=np.asarray([0,0,1,1]);self.assertEqual(association(hist,hand,hand),(1.,0.))
 def test_within_hand_signal(self):
  hist=np.asarray([[10,0],[0,10],[10,0],[0,10]]);hand=np.asarray([0,0,1,1]);category=np.asarray([0,1,0,1]);self.assertEqual(association(hist,hand,category),(1.,1.))
 def test_generator_exact_units_probabilities(self):
  for m in range(4):
   for strength in (0,1):
    z=generate(m,strength,0);self.assertEqual(z['tokens'].shape,(48,200));np.testing.assert_array_equal(z['hist'].sum(axis=1),np.full(48,200));np.testing.assert_allclose(z['probabilities'].sum(axis=1),1,atol=1e-15)
 def test_support_counts_and_folds(self):
  expected=((True,True),(False,False),(False,False),(True,False))
  for m in range(4):
   z=generate(m,0,0);self.assertEqual(tuple(q['ready'] for q in support(z['hand'],z['category'],z['fold'])),expected[m])
 def test_contract_rejections(self):
  for h in (np.zeros((0,2),dtype=int),np.ones((2,513),dtype=int),np.asarray([[1.,2.]]),np.asarray([[0,0]]),np.asarray([[10001,0]])):
   with self.assertRaises(ValueError):association(h,np.zeros(len(h),dtype=int),np.zeros(len(h),dtype=int))
  with self.assertRaises(ValueError):generate(4,0,0)
  with self.assertRaises(ValueError):support(np.asarray([0]),np.asarray([0]),np.asarray([3]))
 def test_invalid_information_table(self):
  for table in ([[1,-1],[0,1]],[[1,float('nan')],[0,1]],[[1,float('inf')],[0,1]],[1,2],np.ones((2,513))):
   with self.assertRaises(ValueError):joint_information(table)
 def test_no_mutation(self):
  z=generate(0,1,0);old={k:v.copy() for k,v in z.items() if isinstance(v,np.ndarray)};association(z['hist'],z['hand'],z['category']);support(z['hand'],z['category'],z['fold'])
  for k in old:np.testing.assert_array_equal(old[k],z[k])

if __name__=='__main__':unittest.main()
