import unittest
from src.statistics.source_positions import intervals
class PositionTests(unittest.TestCase):
 def test_empty(self):
  x=intervals(0,30);self.assertEqual(x['width'],0);self.assertEqual(x['unique_selected'],0)
 def test_short(self):
  x=intervals(12,30);self.assertEqual(x['intervals'],{p:[0,12] for p in ['PREFIX','MIDDLE','TAIL']});self.assertEqual(set(x['pairwise_overlap'].values()),{12});self.assertEqual(x['shortage'],18)
 def test_odd(self):self.assertEqual(intervals(101,30)['intervals']['MIDDLE'],[35,65])
 def test_overlap(self):
  x=intervals(50,30);self.assertEqual(x['pairwise_overlap'],{'PREFIX|MIDDLE':20,'PREFIX|TAIL':10,'MIDDLE|TAIL':20});self.assertEqual(x['unique_selected'],50)
 def test_disjoint(self):self.assertEqual(intervals(100,30)['unique_selected'],90)
 def test_invalid(self):
  for n,q in [(-1,2),(2,0)]:
   with self.assertRaises(ValueError):intervals(n,q)
if __name__=='__main__':unittest.main()
