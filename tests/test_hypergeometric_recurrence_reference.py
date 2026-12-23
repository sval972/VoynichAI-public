import unittest
from src.statistics.hypergeometric_recurrence_reference import recurrence_weights
from src.statistics.allocation_expectation import hypergeometric_weights
class HypergeometricRecurrenceTests(unittest.TestCase):
 def test_complete_small_grid(self):
  for N in range(13):
   for K in range(N+1):
    for n in range(N+1):self.assertEqual(recurrence_weights(N,K,n),hypergeometric_weights(N,K,n))
 def test_positive_lower_support(self):self.assertEqual(recurrence_weights(7,6,5),hypergeometric_weights(7,6,5))
 def test_larger_sparse_support(self):self.assertEqual(recurrence_weights(10000,200,500),hypergeometric_weights(10000,200,500))
 def test_larger_boundary_support(self):self.assertEqual(recurrence_weights(100000,99997,5),hypergeometric_weights(100000,99997,5))
 def test_empty_and_full(self):
  for x in ((0,0,0),(12,0,7),(12,12,7),(12,5,0),(12,5,12)):self.assertEqual(recurrence_weights(*x),hypergeometric_weights(*x))
 def test_invalid_input(self):
  for x in ((3,4,0),(True,0,0),(4,1,5),(1,-1,0),(100001,1,1)):
   with self.assertRaises(ValueError):recurrence_weights(*x)
if __name__=='__main__':unittest.main()
