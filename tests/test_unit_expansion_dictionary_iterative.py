import unittest,sys
from src.statistics.unit_expansion_dictionary_iterative import infer_iterative
from tests.test_unit_expansion_dictionary_on_demand import TestOnDemand
class TestIterative(TestOnDemand):
 def solve(self,rows,words,**kw):return infer_iterative(rows,words,max_expansion=2,max_solutions=1000,**kw)
class TestDepth(unittest.TestCase):
 def test_deep(self):
  n=sys.getrecursionlimit()+500;self.assertLessEqual(n,5000)
  r=infer_iterative([[0]]*n,['ab'],max_expansion=2,max_solutions=1000)
  self.assertEqual(r['status'],'COMPLETE');self.assertEqual(r['solutions'],[[[0,'ab']]]);self.assertEqual(r['word_checks'],n)
 def test_invalid(self):
  with self.assertRaises(ValueError):infer_iterative([[0]],['ab'],max_nodes=True)
