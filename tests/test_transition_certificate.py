import unittest,random,itertools
from fractions import Fraction
from collections import Counter
from src.statistics.transition_certificate import edges,euler_order,path_probability,movement
from src.models.known_key_context import WordModel,decode
class CertificateTests(unittest.TestCase):
 def test_invalid(self):
  for w in [[],['<BOS>']]:
   with self.assertRaises(ValueError):euler_order(w,random.Random(1))
 def test_unique(self):self.assertEqual(euler_order(['a','b','c'],random.Random(4)),[0,1,2])
 def test_cycle_edges(self):
  w=['a','b','a','c','a','b','d']
  for seed in range(20):
   p=euler_order(w,random.Random(seed));self.assertEqual(sorted(p),list(range(len(w))));self.assertEqual(Counter(edges([w[i] for i in p])),Counter(edges(w)))
 def test_repeated_identical(self):
  w=['a']*7;p=euler_order(w,random.Random(1));m=movement(w,[['a']]*7,p);self.assertEqual(m['witness_values_changed'],0);self.assertEqual(m['candidate_values_changed'],0)
 def test_deterministic(self):self.assertEqual(euler_order(list('abacad'),random.Random(5)),euler_order(list('abacad'),random.Random(5)))
 def test_exhaustive_feasible_bound(self):
  m=WordModel([list('abacad')]*4+[list('abac')]*3);cs=[['a'],['b'],['a','c'],['c'],['a'],['d']];d=decode(m,cs);w=d['bigram'];p0=Fraction(*d['best_probability']);cnt=0
  for p in itertools.permutations(range(len(w))):
   ww=[w[i] for i in p]
   if Counter(edges(ww))==Counter(edges(w)):
    self.assertTrue(all(x in cs[i] for x,i in zip(ww,p)));self.assertEqual(path_probability(m,ww),p0);self.assertGreaterEqual(Fraction(*decode(m,[cs[i] for i in p])['best_probability']),p0);cnt+=1
  self.assertGreater(cnt,1)
 def test_ambiguous_increase(self):
  m=WordModel([list('abacad')]*20+[list('bxd')]*30);cs=[['a'],['b'],['a','x'],['c'],['a'],['d']];d=decode(m,cs);self.assertEqual(d['bigram'],list('abacad'));p=[0,3,4,1,2,5];new=decode(m,[cs[i] for i in p]);self.assertEqual(path_probability(m,[d['bigram'][i] for i in p]),Fraction(*d['best_probability']));self.assertGreater(Fraction(*new['best_probability']),Fraction(*d['best_probability']))
 def test_probability_products(self):
  m=WordModel([list('aba')]);self.assertEqual(path_probability(m,list('aba')),m.probability('<BOS>','a')*m.probability('a','b')*m.probability('b','a'))
if __name__=='__main__':unittest.main()
