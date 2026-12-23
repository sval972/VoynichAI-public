import unittest
from src.statistics.original_metric_controls import infer_scores,calibrate,EPS
class OriginalMetricTest(unittest.TestCase):
 def test_finite(self):self.assertEqual(infer_scores({'a':'.1','b':'.2'})['prediction'],'a')
 def test_infinity(self):self.assertFalse(infer_scores({'a':'inf'})['scorable']);self.assertEqual(infer_scores({'a':'inf','b':'.2'})['prediction'],'b')
 def test_exact_tie(self):self.assertIsNone(infer_scores({'a':0,'b':0})['prediction'])
 def test_epsilon(self):self.assertIsNone(infer_scores({'a':0,'b':EPS})['prediction']);self.assertEqual(infer_scores({'a':0,'b':2*EPS})['prediction'],'a')
 def rows(self,a='.1',b='.3'):
  return [dict(truth='a',closed=infer_scores({'a':a,'b':b}),absent=infer_scores({'b':b})) for _ in range(16)]
 def test_calibration(self):self.assertEqual(calibrate(self.rows())['threshold'],'0.2')
 def test_fail(self):self.assertFalse(calibrate(self.rows('.4','.3'))['pass_gate'])
 def test_count(self):self.assertFalse(calibrate(self.rows()[:15])['pass_gate'])
 def test_no_gap(self):
  rows=self.rows();rows[0]['absent']=infer_scores({'b':'.1'});self.assertEqual(calibrate(rows)['reason'],'no_strict_distance_separation')
if __name__=='__main__':unittest.main()
