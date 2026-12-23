import unittest
from src.imaging.abstention_controls import separation_audit

def row(i,d,truth='stem',gate=False,choice='stem'):return dict(id=i,distances=d,truth=truth,gate_rejected=gate,base_choice=choice)
class AbstentionTests(unittest.TestCase):
 def test_strict_separation(self):
  z=separation_audit([row('k',[.1,.3])],[row('u',[.2,.4],None)])
  self.assertEqual(z['tau'],.1);self.assertTrue(z['primary_readiness_prediction_pass'])
 def test_equal_distance_not_separable(self):
  z=separation_audit([row('k',[.1,.3])],[row('u',[.1,.4],None)])
  self.assertFalse(z['strict_score_separation_possible']);self.assertEqual(z['unsupported_accepted'],1)
 def test_zero_collision(self):
  z=separation_audit([row('k',[0,.3])],[row('u',[0,.4],None)])
  self.assertEqual(z['tau'],0);self.assertFalse(z['primary_readiness_prediction_pass'])
 def test_old_gate_overrides_close_distance(self):
  z=separation_audit([row('k',[.1,.3])],[row('u',[0,.4],None,True,None)])
  self.assertEqual(z['unsupported_accepted'],0);self.assertTrue(z['strict_score_separation_possible'])
 def test_tied_unknown_abstains(self):
  z=separation_audit([row('k',[.2,.3])],[row('u',[.1,.1],None,False,None)])
  self.assertEqual(z['unsupported_accepted'],0)
 def test_all_known_maximum(self):
  z=separation_audit([row('k1',[.1,.3]),row('k2',[.2,.3])],[])
  self.assertEqual(z['tau'],.2);self.assertEqual(z['known_retained_correct'],2)
 def test_wrong_known_cannot_be_rescued(self):
  z=separation_audit([row('k',[.1,.3],choice='ring')],[])
  self.assertIsNone(z['tau']);self.assertFalse(z['primary_readiness_prediction_pass'])
 def test_empty_known_rejected(self):
  with self.assertRaises(ValueError):separation_audit([],[])
 def test_nan_rejected(self):
  with self.assertRaises(ValueError):separation_audit([row('k',[float('nan'),.3])],[])
if __name__=='__main__':unittest.main()