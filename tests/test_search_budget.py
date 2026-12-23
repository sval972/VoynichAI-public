import unittest
from tests.test_bag_key_search import request
from src.models.bag_key_search import search as old
from src.models.bag_key_search_v2 import search,validate_request
class BudgetTests(unittest.TestCase):
 def test_complete_5000_equivalence(self):
  for start in range(4):self.assertEqual(old(request(),start),search(request(),start))
 def test_long_budget(self):
  r=request();r['settings']['steps']=50000;s=search(r,0);self.assertEqual(len(s['annealing']),50000);self.assertEqual(s['final_score'],5)
 def test_reject_other(self):
  r=request();r['settings']['steps']=50001
  with self.assertRaises(AssertionError):validate_request(r)
