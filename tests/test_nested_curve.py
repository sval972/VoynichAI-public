import unittest,random
from src.statistics.nested_curve import nested_indices
class NestedCurveTests(unittest.TestCase):
 def test_original_sample_retained(self):
  seed=872;rr=random.Random(seed).sample(range(100),8);d=nested_indices(100,seed,[2,8,32,64],8)
  self.assertEqual(d['2'],sorted(rr[:2]));self.assertEqual(d['8'],sorted(rr))
 def test_extension_uses_continued_rng(self):
  r=random.Random(92);a=r.sample(range(50),8);b=r.sample([i for i in range(50) if i not in a],24)
  self.assertEqual(nested_indices(50,92,[8,32],8)['32'],sorted(a+b))
 def test_nested_unique_complete(self):
  d=nested_indices(64,98,[1,4,8,64],8);self.assertEqual(d['64'],list(range(64)))
  for a,b in zip(['1','4','8'],['4','8','64']):self.assertTrue(set(d[a])<=set(d[b]));self.assertEqual(len(d[a]),int(a))
 def test_repeatable(self):self.assertEqual(nested_indices(20,3,[2,8,16],8),nested_indices(20,3,[2,8,16],8))
 def test_invalid_dimensions(self):
  for args in [(10,1,[],2),(10,1,[2,2],2),(10,1,[0,2],2),(10,1,[2,12],2),(10,1,[2,4],8),(10,1,[4,2],2)]:
   with self.assertRaises(ValueError):nested_indices(*args)
if __name__=='__main__':unittest.main()
