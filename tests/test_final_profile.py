import unittest
from src.statistics.final_profile import profile_envelope
class ProfileTests(unittest.TestCase):
 def test_padding(self):
  r=profile_envelope([[0]],['a'],[4]);self.assertEqual(r['coordinate_maxima'],[4,0,0,0,0])
 def test_empty_subset(self):self.assertEqual(profile_envelope([[]],[],[])['coordinate_maxima'],[0]*5)
 def test_infeasible(self):self.assertIsNone(profile_envelope([],[],[],False)['coordinate_maxima'])
 def test_nonjoint(self):
  r=profile_envelope([[0,1],[2,3]],list('abcd'),[10,1,8,7]);self.assertEqual(r['coordinate_maxima'],[10,7,0,0,0]);self.assertFalse(r['joint_envelope_sets']);self.assertEqual(len(r['nondominated']),2)
 def test_ties(self):
  r=profile_envelope([[0],[1]],list('ab'),[3,3]);self.assertEqual(r['coordinate_attainers'][0],[[0],[1]]);self.assertEqual(r['nondominated'][0]['sets'],[[0],[1]])
 def test_dominated(self):
  r=profile_envelope([[0],[1],[0,1]],list('ab'),[4,2]);self.assertEqual(r['nondominated'],[dict(counts=[4,2,0,0,0],sets=[[0,1]])])
if __name__=='__main__':unittest.main()
