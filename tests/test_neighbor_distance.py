import unittest,math
from fractions import Fraction
from src.statistics.neighbor_distance import lag_examples,NeighborPredictor,flag
class TestNeighbor(unittest.TestCase):
 def setUp(self):self.rows=lag_examples([[list(t) for t in ['ay','bz','qa','xy']],[list(t) for t in ['az','by','za','qx']]])
 def test_indices(self):
  a,b=self.rows[:2];self.assertEqual((a['x'],a['y'],a['a'],a['r'],a['position'],a['c']),('z','q',False,True,1,(2,2,1)));self.assertEqual((b['x'],b['y'],b['a'],b['r'],b['position']),('a','x',False,False,2))
 def test_invalid_windows(self):
  for w in [[],[['a']]*3,[['a'],[],['b'],['c']]]:
   with self.assertRaises(ValueError):lag_examples([w])
 def test_future_and_target_ending(self):
  a=lag_examples([list(map(list,['ay','bz','qa','xy']))])[0];b=lag_examples([list(map(list,['ay','bz','qz','else']))])[0];self.assertEqual(a,b)
 def test_matching_targets(self):
  for r in self.rows:
   before=dict(r)
   for m in ['A','R','AR']:flag(r,m)
   self.assertEqual(r,before)
 def test_normalized(self):
  m=NeighborPredictor(self.rows)
  for e in self.rows:
   pp=[m.probabilities(t,e) for t in range(m.base.A)]
   for k in ['CTX','A','R','AR']:self.assertAlmostEqual(sum(p[k] for p in pp),1);self.assertTrue(all(0<p[k]<1 for p in pp))
 def test_absent_q(self):
  m=NeighborPredictor([{**r,'y':'z'} for r in self.rows]);self.assertIsNone(m.qid)
  for p in [m.probabilities(t,self.rows[0]) for t in range(m.base.A)]:self.assertTrue(all(v==p['CTX'] for v in p.values()))
 def test_unseen(self):
  m=NeighborPredictor(self.rows);e={**self.rows[0],'c':(1,1,7)}
  for p in [m.probabilities(t,e) for t in range(m.base.A)]:
   for v in p.values():self.assertAlmostEqual(v,p['CTX'])
 def test_identical_flags(self):
  rr=[{**r,'r':r['a']} for r in self.rows];m=NeighborPredictor(rr)
  for e in rr:
   for t in range(m.base.A):p=m.probabilities(t,e);self.assertEqual(p['A'],p['R']);self.assertEqual(p['A'],p['AR'])
 def test_remote_only_control(self):
  rr=[dict(x='y' if a else 'z',y='q' if r else 'z',c=(2,2,1),a=a,r=r) for a in [False,True] for r in [False,True] for _ in range(100)];m=NeighborPredictor(rr);g=[]
  for e in rr:
   p=m.probabilities(m.base.ids[e['y']],e);g.append(math.log2(p['R']/p['A']))
  self.assertGreater(sum(g)/len(g),.8)
 def test_rational_fixture(self):
  rr=[dict(x='y',y='q',c=(2,2,1),a=True,r=False)]*2+[dict(x='n',y='z',c=(2,2,1),a=False,r=True)];m=NeighborPredictor(rr);u=Fraction(5,9);base=(2+20*u)/23;new=(2+20*base)/22;p=m.probabilities(m.qid,rr[0]);self.assertAlmostEqual(p['A'],float(new))
 def test_empty_training(self):
  with self.assertRaises(ValueError):NeighborPredictor([])
if __name__=='__main__':unittest.main()
