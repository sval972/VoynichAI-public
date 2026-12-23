import unittest,itertools
from fractions import Fraction
from src.statistics.multiplicity import partition,collision_pairs,stratum,aggregate

def explicit(words):return sum(a==b for w in words for i,a in enumerate(w) for b in w[i+1:])
def enumerated(words):
 n=len(words);length=len(words[0]);slots=tuple(u for w in words for u in w);arrangements=set(itertools.permutations(slots));ep=Fraction(sum(explicit([a[i*length:(i+1)*length] for i in range(n)]) for a in arrangements),len(arrangements));colperms=[set(itertools.permutations(w[j] for w in words)) for j in range(length)];products=list(itertools.product(*colperms));ec=Fraction(sum(explicit(list(zip(*cols))) for cols in products),len(products));return ep,ec
class MultiplicityTests(unittest.TestCase):
 def test_invariance(self):
  for w in ['abab','aabb','abba','bbaa']:self.assertEqual(partition(w),[2,2]);self.assertEqual(collision_pairs(w),2)
 def test_rename(self):self.assertEqual(partition(['shape_a','shape_b','shape_a']),partition('xyx'))
 def test_one_word(self):
  s=stratum(['ababa']);self.assertEqual(Fraction(s['pool_expected']),4);self.assertEqual(Fraction(s['column_expected']),4)
 def test_one_column(self):
  s=stratum(['a','b','b']);self.assertEqual((s['observed_pairs'],s['pool_expected'],s['column_expected']),(0,'0','0'))
 def test_identical(self):
  s=stratum(['aaa','aaa']);self.assertEqual(s['observed_pairs'],6);self.assertEqual(s['pool_expected'],'6');self.assertEqual(s['column_expected'],'6')
 def test_positive(self):s=stratum(['aa','bb']);self.assertGreater(s['observed_pairs'],Fraction(s['column_expected']))
 def test_negative(self):s=stratum(['ab','ba']);self.assertLess(s['observed_pairs'],Fraction(s['column_expected']))
 def test_exhaustive_binary(self):
  for n,length in [(1,1),(1,3),(2,1),(2,2),(2,3),(3,2)]:
   for flat in itertools.product('ab',repeat=n*length):
    words=[flat[i*length:(i+1)*length] for i in range(n)];s=stratum(words);ep,ec=enumerated(words);self.assertEqual(Fraction(s['pool_expected']),ep);self.assertEqual(Fraction(s['column_expected']),ec)
 def test_aggregate_weighting(self):
  a=dict(stratum(['aa','bb']),folio_group='f1');b=dict(stratum(['ab']*4),folio_group='f2');v,fs=aggregate([a,b]);self.assertEqual(Fraction(v['primary']['observed_per_token']),Fraction(1,2));self.assertEqual(Fraction(v['pooled']['observed_per_token']),Fraction(1,3))
 def test_guard(self):
  for words in [[],[[]],[['a'],['a','b']]]:
   with self.assertRaises(ValueError):stratum(words)
if __name__=='__main__':unittest.main()
