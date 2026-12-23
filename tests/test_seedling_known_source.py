import unittest,math
from decimal import Decimal,localcontext
import numpy as np
from src.statistics.seedling_known_source import feature_counts,score_matrices,decide,summarize
class Fixtures(unittest.TestCase):
 def test_pattern(self):self.assertEqual(feature_counts(['seems','beams'])['pattern'],{'2,2,1':.5,'1,1,1,1,1':.5})
 def test_long_exclusion(self):z=feature_counts(['a'*51,'bb']);self.assertEqual(z['pattern'],{'2':1});self.assertEqual(z['long_excluded'],1);self.assertEqual(len(z['frequency']),2)
 def test_empty(self):z=feature_counts([]);self.assertEqual(z['pattern'],{});self.assertEqual(z['frequency'],[])
 def test_length_same_population(self):self.assertEqual(feature_counts(['a'*51,'bb','bc'])['length'],{2:1})
 def test_sorted_frequency(self):self.assertEqual(feature_counts(['aaa','b'])['frequency'],[.75,.25])
 def test_matrix_scalar_decimal(self):
  q=[feature_counts(['aa','b','ab']),feature_counts([])];r=[feature_counts(['cc','d','cd']),feature_counts(['aaa','b'])];m=score_matrices(q,r)
  for method in m:
   for i,a in enumerate(q):
    for j,b in enumerate(r):
     field='frequency' if method=='ORIGINAL_FREQUENCY' else 'pattern' if method=='ORIGINAL_PATTERN' else 'length';x=a[field];y=b[field]
     if isinstance(x,list):x=dict(enumerate(x));y=dict(enumerate(y))
     with localcontext() as c:
      c.prec=50;bc=sum((Decimal(str(v))*Decimal(str(y.get(k,0)))).sqrt() for k,v in x.items());d=float(-bc.ln()) if bc else math.inf
     self.assertTrue(math.isinf(d) and math.isinf(m[method][i,j]) or abs(d-m[method][i,j])<1e-12)
 def test_same_group_document_ties(self):self.assertEqual(decide([0,0,1],['a','b','c'],['x','x','y'])['prediction'],'x')
 def test_other_group_ties(self):self.assertIsNone(decide([0,0],['a','b'],['x','y'])['prediction'])
 def test_absent_all_variants(self):self.assertEqual(decide([0,.1,.2],['a','b','c'],['x','x','y'],'x')['nearest_documents'],['c'])
 def test_epsilon(self):self.assertIsNone(decide([0,5e-13],['a','b'],['x','y'])['prediction'])
 def test_infinite(self):self.assertFalse(decide([math.inf],['a'],['x'])['scorable'])
 def rows(self,n=300,absent=.2):return [dict(name='a',truth='x',closed=decide([.1],['a'],['x']),absent=decide([absent],['b'],['y']),eligibility_reasons=[]) for i in range(n)]
 def test_gate_pass(self):self.assertAlmostEqual(summarize(self.rows())['threshold'],.15)
 def test_gate_coverage(self):self.assertFalse(summarize(self.rows(299))['absence_gate_pass'])
 def test_gate_no_separation(self):self.assertFalse(summarize(self.rows(absent=.05))['absence_gate_pass'])
 def test_gate_missing_coverage_retained(self):z=self.rows();z[0]['eligibility_reasons']=['noquery'];self.assertEqual(summarize(z)['eligible_queries'],299)
if __name__=='__main__':unittest.main()
