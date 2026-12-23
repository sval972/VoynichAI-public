import unittest,random
from collections import Counter
from src.statistics.conditional_targets import expand,permutation,assign,support,products,exact_probabilities
from src.statistics.matched_prediction import BoundaryPredictor
class ConditionalTargetTests(unittest.TestCase):
 def rows(self):return [dict(x=x,c=[3,3,0],y=y) for x,y in [('a','q'),('a','q'),('b','r'),('b','r')]]+[dict(x='c',c=[1,1,0],y='s')]
 def test_expand(self):
  m=BoundaryPredictor(self.rows());self.assertEqual(BoundaryPredictor(expand(m.snapshot())).snapshot(),m.snapshot())
 def test_marginals(self):
  rows=self.rows();p=permutation(rows,42);rr=assign(rows,p);self.assertEqual(Counter((tuple(r['c']),r['y']) for r in rows),Counter((tuple(r['c']),r['y']) for r in rr));self.assertEqual([r['x'] for r in rows],[r['x'] for r in rr])
 def test_determinism(self):self.assertEqual(permutation(self.rows(),42),permutation(self.rows(),42))
 def test_fixed(self):
  rows=[dict(x='a',c=[1,1,0],y='x')]*5;self.assertEqual(assign(rows,permutation(rows,1)),rows);self.assertEqual(support(rows)['multiple_y_rows'],0)
 def test_products(self):
  rows=self.rows();m=BoundaryPredictor(rows);ref=assign(rows,permutation(rows,4));mm=BoundaryPredictor(ref);a=products(m,rows);b=products(mm,assign(rows,permutation(rows,7)));self.assertEqual(a['U'],b['U']);self.assertEqual(a['CTX'],b['CTX']);self.assertEqual(m.snapshot()['controls'],mm.snapshot()['controls'])
 def test_exact_probabilities(self):
  m=BoundaryPredictor(self.rows())
  for y in ['q','r','s','unknown']:
   for x in ['a','b','new']:
    exact=exact_probabilities(m,y,[3,3,0],x);p=m.probabilities(m.ids.get(y,0),[3,3,0],x)
    for k in p:self.assertAlmostEqual(float(exact[k]),p[k],places=14)
 def test_refit_changes(self):
  rows=self.rows();m=BoundaryPredictor(rows);rr=assign(rows,[0,2,1,3,4]);mm=BoundaryPredictor(rr);self.assertNotEqual(m.snapshot()['edges'],mm.snapshot()['edges']);self.assertEqual(m.snapshot()['outcome_counts'],mm.snapshot()['outcome_counts'])
 def test_reject_context_cross(self):
  with self.assertRaises(ValueError):assign(self.rows(),[4,1,2,3,0])
if __name__=='__main__':unittest.main()
