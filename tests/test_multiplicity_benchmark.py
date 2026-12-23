import unittest
from fractions import Fraction
from src.statistics.multiplicity_benchmark import fingerprint,supported,distance,infer,calibrate,accepted
class BenchmarkTest(unittest.TestCase):
 def fixture(self,repeat=False,count=50):return fingerprint([('a'*n if repeat else 'abcdef'[:n]) for n in range(2,7) for _ in range(count)])
 def test_partition(self):self.assertEqual(fingerprint(['abba','abca'])['histograms']['4'],{'2,1,1':1,'2,2':1})
 def test_identity(self):self.assertEqual(distance(self.fixture(),self.fixture()),0)
 def test_disjoint(self):self.assertEqual(distance(self.fixture(),self.fixture(True)),1)
 def test_half(self):
  a=self.fixture();b=fingerprint([('a'*n if i%2 else 'abcdef'[:n]) for n in range(2,7) for i in range(50)]);self.assertEqual(distance(a,b),Fraction(1,2))
 def test_ties(self):self.assertIsNone(infer(self.fixture(),{'X':self.fixture(),'Y':self.fixture()})['prediction'])
 def test_anonymous(self):self.assertEqual(infer(self.fixture(),{'X':self.fixture(),'Y':self.fixture(True)})['prediction'],'X')
 def test_support(self):
  self.assertTrue(supported(self.fixture(count=5),5));self.assertFalse(supported(self.fixture(count=4),5));self.assertFalse(infer(self.fixture(),{'X':self.fixture(count=49)})['scorable'])
 def test_missing_length(self):
  with self.assertRaises(ValueError):distance(fingerprint(['ab']),self.fixture())
 def calrows(self,a='1/10',b='3/10'):
  return [{'truth':'X','closed':{'scorable':True,'prediction':'X','minimum':a},'absent':{'scorable':True,'prediction':'Y','minimum':b}} for _ in range(16)]
 def test_calibration(self):self.assertEqual(calibrate(self.calrows())['threshold'],'1/5')
 def test_equal_fail(self):self.assertFalse(calibrate(self.calrows('1/10','1/10'))['pass_gate'])
 def test_wrong_fail(self):
  rows=self.calrows();rows[0]['closed']['prediction']='Y';self.assertEqual(calibrate(rows)['reason'],'closed_rank_failure')
 def test_no_threshold(self):self.assertFalse(accepted({'prediction':'X','minimum':'0'},None))
 def test_invariance(self):
  words=['abba','abca','aabbcc'];self.assertEqual(fingerprint(words),fingerprint([w[::-1] for w in words]));self.assertEqual(fingerprint(words),fingerprint([''.join(sorted(w)) for w in words]))
if __name__=='__main__':unittest.main()
