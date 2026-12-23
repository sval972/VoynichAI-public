import unittest
from fractions import Fraction
from src.statistics.rank_frequency_benchmark import feature,frequency_distance,support,infer
class RankFrequencyTest(unittest.TestCase):
 def test_counts(self):self.assertEqual(feature(['abba','c'])['rank_counts'],[2,2,1])
 def test_identity(self):self.assertEqual(frequency_distance(feature(['aba']),feature(['xyx'])),0)
 def test_padding(self):self.assertEqual(frequency_distance(feature(['aaaa']),feature(['abcd'])),Fraction(3,4))
 def test_half(self):self.assertEqual(frequency_distance(feature(['aaaa']),feature(['aabb'])),Fraction(1,2))
 def test_empty(self):
  with self.assertRaises(ValueError):frequency_distance(feature([]),feature(['x']))
 def test_size(self):
  self.assertTrue(support(feature(['ab']*500),'query','FREQUENCY'));self.assertFalse(support(feature(['ab']*499),'query','FREQUENCY'));self.assertFalse(support(feature(['ab']*500),'query','PARTITION'))
 def test_nonletter(self):self.assertFalse(support(feature(['a1']*500),'query','FREQUENCY'))
 def test_invariant(self):
  a=feature(['abba','abca']);self.assertEqual(a,feature(['baab','acba']));self.assertEqual(a,feature(['xyyx','xyzx']))
 def test_combination(self):
  q=feature(['abcdef'[:n] for n in range(2,7) for _ in range(100)]);c=feature(['a'*n for n in range(2,7) for _ in range(2000)]);p=infer(q,{'X':c},'PARTITION');f=infer(q,{'X':c},'FREQUENCY');m=infer(q,{'X':c},'COMBINED');self.assertEqual(Fraction(m['minimum']),(Fraction(p['minimum'])+Fraction(f['minimum']))/2)
 def test_tie(self):
  q=feature(['ab']*500);c=feature(['ab']*10000);self.assertIsNone(infer(q,{'X':c,'Y':c},'FREQUENCY')['prediction'])
if __name__=='__main__':unittest.main()
