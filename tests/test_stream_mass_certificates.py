import unittest
from fractions import Fraction as F
from src.statistics.stream_mass_certificates import classify
class Certificates(unittest.TestCase):
 def test_score(self):self.assertEqual(classify(10,2,3,1,False)['category'],'score_defect')
 def test_search(self):self.assertEqual(classify(10,3,2,1,False)['category'],'search_defect')
 def test_tie(self):self.assertEqual(classify(10,2,2,1,False)['category'],'inconclusive_tie')
 def test_correct(self):self.assertEqual(classify(10,3,3,1,True)['category'],'correct')
 def test_majority(self):self.assertTrue(classify(10,6,2,1,False)['truth_unique_mass_maximizer_certified'])
 def test_half_not_unique(self):self.assertFalse(classify(10,5,2,1,False)['truth_unique_mass_maximizer_certified'])
 def test_invalid_disjoint(self):
  with self.assertRaises(ValueError):classify(3,2,2,1,False)
 def test_invalid_same(self):
  with self.assertRaises(ValueError):classify(3,1,2,1,True)
 def test_invalid_positive(self):
  for k in range(4):
   args=[10,2,3,1];args[k]=0
   with self.assertRaises(ValueError):classify(*args,False)
 def test_invalid_numeric(self):
  for x in (True,1.0,-1,'1'):
   with self.assertRaises(ValueError):classify(10,x,3,1,False)
 def test_huge(self):
  n=10**100;self.assertEqual(classify(n,F(n,3),F(n,2),1,False)['category'],'score_defect')
 def test_max_path_counterexample(self):
  from src.statistics.context_reading_graph import ContextReadingGraph
  g=ContextReadingGraph({'x':['a'],'xx':['aa','b']},{'a':F(1),'b':F(3,2)},{(a,b):F(1) for a in 'ab' for b in 'ab'});r=g.parse(['xx']);edges,n=g.edges(['xx']);t=g.stream_mass(edges,n,'aa')
  self.assertEqual(r['selected_plaintext'],'b');self.assertEqual(classify(r['total_weight'],t,r['selected_stream_weight'],r['best_path_weight'],False)['category'],'search_defect')
 def test_rational_partitions(self):
  for d in (1,7,10**30):
   for t in range(1,10):
    for s in range(1,10-t):
     r=classify(F(10,d),F(t,d),F(s,d),F(1,d),False);self.assertEqual(r['truth_unique_mass_maximizer_certified'],t>5);self.assertEqual(r['category'],'score_defect' if s>t else 'search_defect' if t>s else 'inconclusive_tie')
if __name__=='__main__':unittest.main()