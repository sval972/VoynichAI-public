import unittest
from src.statistics.acceptance_frontier import frontier
from fractions import Fraction
class FrontierTest(unittest.TestCase):
 def row(self,i,c='1/10',a='3/10',prediction='X'):
  return dict(query_id=str(i),truth='X',closed=dict(scorable=True,prediction=prediction,minimum=c),absent=dict(scorable=True,prediction='Y',minimum=a))
 def test_separated(self):
  r=frontier([self.row(i) for i in range(4)]);self.assertEqual(r['zero_error_max_correct'],4);self.assertEqual(r['target_minimum']['absent_false_accepts'],0)
 def test_tied_events(self):
  r=frontier([self.row(i,a='1/10') for i in range(4)]);self.assertEqual(r['zero_error_max_correct'],0);self.assertEqual(r['target_minimum']['absent_false_accepts'],4);self.assertEqual(len(r['curve']),2)
 def test_wrong(self):
  r=frontier([self.row(i,prediction='Y') for i in range(4)]);self.assertEqual(r['rank_ceiling'],0);self.assertFalse(r['target_reachable']);self.assertIsNone(r['target_minimum'])
 def test_abstain(self):
  rows=[self.row(1,prediction=None)];rows[0]['absent']['scorable']=False;r=frontier(rows);self.assertEqual(len(r['curve']),1);self.assertEqual(r['queries'],1);self.assertEqual(r['closed_scorable'],1);self.assertEqual(r['absent_scorable'],0)
 def test_zero(self):
  r=frontier([self.row(1,c='0')]);self.assertEqual(r['curve'][0]['threshold'],'-1');self.assertEqual(r['curve'][1]['threshold'],'0');self.assertEqual(r['curve'][1]['correct'],['1'])
 def test_monotone(self):
  r=frontier([self.row(i,c=str(Fraction(i,10)),a=str(Fraction(i+1,10))) for i in range(6)])
  for a,b in zip(r['curve'],r['curve'][1:]):
   for k in ['correct','wrong','absent_false']:self.assertLessEqual(set(a[k]),set(b[k]))
 def test_known_wrong_constraint(self):
  rows=[self.row(i,c='2/10') for i in range(3)]+[self.row(3,c='1/10',prediction='Y')];r=frontier(rows);self.assertTrue(r['target_reachable']);self.assertIsNone(r['target_with_zero_known_wrong'])
 def test_ceiling_target(self):self.assertEqual(frontier([self.row(i) for i in range(5)])['target_correct'],4)
if __name__=='__main__':unittest.main()
