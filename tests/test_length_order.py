import unittest,random
from src.statistics.length_order import conditioned_order,movement
class LengthOrderTests(unittest.TestCase):
 def test_invariants(self):
  lengths=[1,2,1,4,2,3,3,2,1]
  for seed in range(20):
   o=conditioned_order(lengths,random.Random(seed));self.assertEqual(sorted(o),list(range(len(lengths))));self.assertEqual([lengths[i] for i in o],lengths);self.assertEqual(o[3],3)
 def test_unique(self):self.assertEqual(conditioned_order([1,2,3],random.Random(1)),[0,1,2])
 def test_empty(self):self.assertEqual(conditioned_order([],random.Random(1)),[])
 def test_determinism(self):self.assertEqual(conditioned_order([2]*8,random.Random(5)),conditioned_order([2]*8,random.Random(5)))
 def test_movement(self):
  self.assertEqual(movement([1,0,2],[['a'],['a'],['b']]),dict(identity_moved=2,candidate_values_changed=0));self.assertEqual(movement([1,0],[['a'],['b']]),dict(identity_moved=2,candidate_values_changed=2))
 def test_negative(self):
  with self.assertRaises(ValueError):conditioned_order([-1],random.Random(1))
if __name__=='__main__':unittest.main()
