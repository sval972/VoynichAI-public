import unittest,math
from fractions import Fraction
from src.statistics.qy_compression import QYModel,from_snapshot

def rows(items):return [dict(x=x,y=y,c=(3,3,0)) for x,y in items]
class TestQY(unittest.TestCase):
 def setUp(self):self.data=rows([('y','q')]*4+[('y','a')]+[('n','b')]*3+[('n','q')]);self.m=QYModel(self.data)
 def test_normalized_unknown(self):
  for x in ['y','n','z']:
   for c in [(3,3,0),(1,2,1)]:
    pp=[self.m.probabilities(t,c,x) for t in range(self.m.base.A)]
    for name in ['CTX','EDGE','YEND','QY']:self.assertAlmostEqual(sum(p[name] for p in pp),1);self.assertTrue(all(0<p[name]<1 for p in pp))
 def test_complement_factor(self):
  q=self.m.qid;pq=self.m.probabilities(q,(3,3,0),'y');ratios=[]
  for t in range(self.m.base.A):
   p=self.m.probabilities(t,(3,3,0),'y')
   if t!=q:ratios.append(p['QY']/p['CTX'])
  for r in ratios:self.assertAlmostEqual(r,(1-pq['QY'])/(1-pq['CTX']))
 def test_absent_q(self):
  m=QYModel(rows([('y','a'),('n','b')]))
  self.assertIsNone(m.qid);t=m.base.ids.get('q',0);p=m.probabilities(t,(3,3,0),'y');self.assertEqual(p['QY'],p['CTX'])
 def test_unseen_context(self):
  for t in range(self.m.base.A):
   p=self.m.probabilities(t,(1,1,2),'y');self.assertAlmostEqual(p['QY'],p['CTX']);self.assertAlmostEqual(p['YEND'],p['CTX'])
 def test_nonq_redistribution(self):
  a=QYModel(rows([('y','q'),('y','a'),('n','b'),('n','q')]));b=QYModel(rows([('y','q'),('y','b'),('n','a'),('n','q')]))
  for x in ['y','n']:
   for m in [a,b]:self.assertAlmostEqual(m.probabilities(m.qid,(3,3,0),x)['QY'],a.probabilities(a.qid,(3,3,0),x)['QY'])
 def test_sta_labels(self):
  m=QYModel(rows([('A2','D1'),('A1','B2')]),y_unit='A2',q_unit='D1');self.assertEqual(m.qid,m.base.ids['D1']);self.assertEqual(set(b for b,c in m.counts),{True,False})
 def test_empty(self):
  with self.assertRaises(ValueError):QYModel([])
 def test_rational(self):
  t=self.m.qid;u=Fraction(2*5+1,2*9+4);ctx=(5+20*u)/29;r=(4+20*ctx)/25;p=self.m.probabilities(t,(3,3,0),'y');self.assertAlmostEqual(p['QY'],float(r));self.assertAlmostEqual(p['YEND'],float(r))
 def test_snapshot_roundtrip(self):self.assertEqual(QYModel(from_snapshot(self.m.base.snapshot())).snapshot(),self.m.snapshot())
 def test_binary_alphabet_equivalence(self):
  # One fitted letter plus UNK: q versus complement is the full outcome partition.
  m=QYModel(rows([('y','q'),('n','q')]))
  for t in range(2):
   p=m.probabilities(t,(3,3,0),'y');self.assertAlmostEqual(p['QY'],p['YEND'])
if __name__=='__main__':unittest.main()
