import unittest
from fractions import Fraction as F
from src.statistics.exact_bigram_key import ExactBigramKey,count_streams
class Keys(unittest.TestCase):
 def make(self,streams=((0,1,0),)):return ExactBigramKey(count_streams(streams,2),[F(2),F(1)],[[F(3),F(1)],[F(1,2),F(2)]])
 def test_boundary(self):self.assertEqual(count_streams([[0],[1]],2)['pairs'],[[0,0],[0,0]])
 def test_empty(self):self.assertEqual(self.make([]).score([0,1]),1)
 def test_ratio(self):
  g=self.make();self.assertEqual(g.swap_ratio([0,1],0,1),g.score([1,0])/g.score([0,1]))
 def test_double_overlap(self):
  g=self.make([[0,0,1,1,0]]);self.assertEqual(g.swap_ratio([0,1],0,1),g.score([1,0])/g.score([0,1]))
 def test_absent(self):self.assertEqual(self.make([]).swap_ratio([0,1],0,1),1)
 def test_bad_key(self):
  for k in ([0,0],[0],[False,1],[0,2],'01'):
   with self.assertRaises(ValueError):self.make().score(k)
 def test_bad_stream(self):
  for s in ([[True]],[[2]],['01'],None):
   with self.assertRaises(ValueError):count_streams(s,2)
 def test_bad_weight(self):
  for x in (0,-1,True,.5):
   with self.assertRaises(ValueError):ExactBigramKey(count_streams([],2),[x,1],[[1,1],[1,1]])
 def test_bad_pair(self):
  for a,b in [(0,0),(False,1),(-1,1),(0,2)]:
   with self.assertRaises(ValueError):self.make().swap_ratio([0,1],a,b)
 def test_no_tie_moves(self):self.assertEqual(self.make([]).search([0,1])['trajectory'],[dict(key=[0,1],ratio=F(1),pair=None)])
 def test_cap(self):
  g=self.make();s=g.search([1,0],0);self.assertEqual(s['key'],[1,0]);self.assertEqual(s['converged'],g.best_swap([1,0])[0]is None)
 def test_strict_search(self):
  g=self.make();s=g.search([1,0]);self.assertTrue(s['converged']);self.assertTrue(all(x['ratio']>1 for x in s['trajectory'][1:]))
 def test_bad_counts(self):
  for c in (dict(starts=[-1,0],pairs=[[0,0],[0,0]]),dict(starts=[True,0],pairs=[[0,0],[0,0]]),dict(starts=[0,0],pairs=[[0]])):
   with self.assertRaises(ValueError):ExactBigramKey(c,[1,1],[[1,1],[1,1]])
 def test_one_letter(self):
  g=ExactBigramKey(count_streams([[0,0]],1),[F(2)],[[F(3)]]);self.assertEqual(g.score([0]),6);self.assertTrue(g.search([0])['converged'])
if __name__=='__main__':unittest.main()