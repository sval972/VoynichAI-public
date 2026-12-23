import unittest,math
from src.statistics.boundary_attribution import aggregate,stats,unit_label
class AttributionTests(unittest.TestCase):
 def row(self,g,x='a',y='b',known=True):return dict(gain=g,x=x,y=y,c=[3,3,0],fold=0,known_target=known)
 def test_cancellation(self):
  a,_,_=aggregate([self.row(2),self.row(-3)]);self.assertEqual((a['ALL']['gain_sum'],a['ALL']['positive_sum'],a['ALL']['negative_sum']),(-1,2,-3))
 def test_weights(self):
  r=[self.row(1)]*3+[self.row(-1,x='z')];a,c,_=aggregate(r);self.assertEqual(a['ALL']['mean'],.5);self.assertEqual(sum(x['contribution'] for x in c if x['partition']=='ALL' and x['dimension']=='ending'),.5)
 def test_unknown(self):
  a,_,_=aggregate([self.row(1),self.row(-2,known=False)]);self.assertEqual(a['KNOWN']['n'],1);self.assertEqual(a['KNOWN']['mean'],1);self.assertEqual(a['ALL']['mean'],-.5)
 def test_empty(self):
  a,c,t=aggregate([]);self.assertIsNone(a['ALL']['mean']);self.assertIsNone(a['KNOWN']['contribution']);self.assertEqual(c,[])
 def test_conservation(self):
  a,c,t=aggregate([self.row(1,x='a'),self.row(2,x='c'),self.row(-1,y='q')],True)
  for dim in {x['dimension'] for x in c}:self.assertEqual(sum(x['gain_sum'] for x in c if x['dimension']==dim and x['partition']=='ALL'),2)
 def test_ties(self):
  _,_,t=aggregate([self.row(-1,x='z'),self.row(1,x='a')]);v=next(x for x in t if x['partition']=='ALL' and x['dimension']=='ending');self.assertEqual([x['key'] for x in v['cells']],['a','z'])
 def test_literal_labels(self):
  self.assertEqual(unit_label('A2',{'A2':'y'}),dict(unit='A2',spelling='y'));self.assertEqual(unit_label('A2'),dict(unit='A2',spelling='A2'))
if __name__=='__main__':unittest.main()
