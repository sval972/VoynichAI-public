import unittest,itertools,math
import numpy as np
from src.imaging.null_posterior_diagnosis import repeat_scores,null_score
class NullPosteriorTests(unittest.TestCase):
 def test_tied_frames_blank_greedy_nonempty_beam(self):
  a=np.zeros((3,2));g=null_score(a,'greedy');b=null_score(a,'beam32');self.assertEqual(g['predicted_labels'],[]);self.assertEqual(b['predicted_labels'],[1]);self.assertTrue(b['all_frames_argmax_blank']);self.assertAlmostEqual(math.exp(b['empty_log_probability']),1/8);self.assertAlmostEqual(math.exp(b['exact_selected_log_probability']),6/8)
 def test_repeat_empty_identity(self):
  a=np.array([[.3,-.4,1.2],[1.,.2,-.2]]);base=null_score(a,'greedy')['empty_log_probability']
  for k in (1,2,4,8):self.assertAlmostEqual(null_score(repeat_scores(a,k),'greedy')['empty_log_probability'],k*base,places=12)
 def test_repeat_rows_exact(self):
  a=np.arange(12.).reshape(4,3);b=repeat_scores(a,4)
  for k in range(4):np.testing.assert_array_equal(b[4*k:4*k+4],a)
 def test_no_source_mutation(self):
  a=np.ones((3,2));old=a.copy();null_score(a,'beam32');repeat_scores(a,4);np.testing.assert_array_equal(a,old)
 def test_greedy_collapse_identity(self):
  a=np.full((8,3),-20.);path=[1,1,0,2,2,2,0,1]
  for t,k in enumerate(path):a[t,k]=20
  z=null_score(a,'greedy');self.assertEqual(z['nonblank_argmax_frames'],6);self.assertEqual(z['neighboring_equal_nonblank_frames'],3);self.assertEqual(z['decoded_length'],3)
 def test_extreme_stable(self):
  a=np.array([[1000.,-1000.],[-1000.,1000.]]);z=null_score(a,'beam32');self.assertTrue(math.isfinite(z['empty_log_probability']));self.assertTrue(math.isfinite(z['exact_selected_log_probability']))
 def test_bad_scores(self):
  for a in (np.zeros((0,2)),np.zeros((513,2)),np.zeros((3,31)),np.array([[np.nan,0]]),np.array([[10001.,0]])):
   with self.assertRaises(ValueError):null_score(a,'greedy')
 def test_bad_repetition(self):
  for k in (0,3,16):
   with self.assertRaises(ValueError):repeat_scores(np.zeros((40,2)),k)
  with self.assertRaises(ValueError):repeat_scores(np.zeros((100,2)),8)
if __name__=='__main__':unittest.main()
