import itertools,random,unittest
from tools.independent_final_certificate import maximum_compatible
class CertificateTests(unittest.TestCase):
 def test_random_graphs(self):
  rng=random.Random(8484)
  for k in range(10):
   for _ in range(20):
    edges={p for p in itertools.combinations(range(k),2) if rng.random()<.35};valid=[list(s) for n in range(k+1) for s in itertools.combinations(range(k),n) if not any(p in edges for p in itertools.combinations(s,2))];a=max(map(len,valid));maxima=[s for s in valid if len(s)==a];r=maximum_compatible(range(k),edges);self.assertEqual((r['alpha'],r['first_maximum'],r['maximum_count']),(a,min(maxima),len(maxima)))
 def test_cap(self):
  with self.assertRaises(RuntimeError):maximum_compatible(range(9),set(),1)
