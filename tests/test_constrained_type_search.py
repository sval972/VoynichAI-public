import unittest,itertools
from tests.test_bag_key_search import request
from src.models.bag_key_search_v2 import search as old,initial_key as old_initial
from src.models.bag_key_search_v3 import search,validate_request,Objective,allowed_pair

def extended():
 r=request();r['initial_keys']=[old_initial(r,s) for s in range(4)];r['partition']=None;return r
class ConstraintTests(unittest.TestCase):
 def test_complete_unconstrained_equivalence(self):
  for st in range(4):self.assertEqual(old(request(),st),search(extended(),st))
 def test_partition_preserved(self):
  r=extended();r['partition']={'cipher':[0],'plain':[1]};r['initial_keys']=[[1,0,2]]*4;x=search(r,0);self.assertEqual(x['final_key'][0],1);self.assertTrue(all(e['pair']==[1,2] for e in x['annealing']));self.assertTrue(all(len(e['deltas'])==1 for e in x['greedy']))
 def test_invalid_initial(self):
  r=extended();r['initial_keys'][0]=[0,0,2]
  with self.assertRaises(AssertionError):validate_request(r)
 def test_wrong_partition(self):
  r=extended();r['partition']={'cipher':[0],'plain':[2]}
  with self.assertRaises(AssertionError):validate_request(r)
 def test_incremental(self):
  r=extended();r['partition']={'cipher':[0],'plain':[1]};r['initial_keys']=[[1,0,2]]*4;o=Objective(r,r['initial_keys'][0]);p=o.pairs[0];d,c=o.trial(p);o.apply(p,d,c);self.assertEqual(o.score,Objective(r,o.key).score)
 def test_type_weights(self):
  r=extended()
  for b in r['cipher_bags']:b['weight']=1
  self.assertEqual(Objective(r,[0,1,2]).score,2)
 def test_frozen_fields(self):
  r=extended();r['truth']=[0,1,2]
  with self.assertRaises(AssertionError):validate_request(r)
