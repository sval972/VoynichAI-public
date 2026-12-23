import unittest
from fractions import Fraction as F
from src.statistics.exact_positional_entropy import *
class Entropy(unittest.TestCase):
 def test_binary(self):self.assertEqual(entropy({'a':1,'b':1}),{'2':F(1)})
 def test_one_third(self):self.assertEqual(entropy({'a':1,'b':2}),{'2':F(-2,3),'3':F(1)})
 def test_deterministic(self):self.assertEqual(entropy({'a':1,'b':0}),{})
 def test_empty_invalid(self):
  for w in ({},{'a':0},{'a':-1},{'a':.5},{'a':True}):
   with self.assertRaises(ValueError):entropy(w)
 def test_factor(self):self.assertEqual(factors(360),{2:3,3:2,5:1})
 def test_conditional_deterministic(self):self.assertEqual(conditional([('a','b',1),('c','d',1)]),{})
 def test_conditional_empty(self):
  with self.assertRaises(ValueError):conditional([])
 def test_common_positions(self):
  r=measure(code_words(F(1,2)));self.assertEqual(r['common_bigram'],{'2':F(1,2)});self.assertEqual(r['common_gain'],{})
 def test_naive_cohort(self):self.assertEqual(measure(code_words(F(1,2)))['raw_difference'],{'2':F(-1,6)})
 def test_positions(self):self.assertEqual(measure(code_words(F(1,2)))['positional'],[{},{},{},{'2':F(1)}])
 def test_cyclic(self):self.assertEqual(cyclic_original(code_words(F(1,2))),dict(bigram={'2':F(1,4)},trigram={'2':F(1,4)},gain={}))
 def test_shuffle(self):
  r=measure(code_words(F(1,2),True));self.assertEqual(r['common_bigram'],{'2':F(1,4),'3':F(1)});self.assertEqual(r['common_trigram'],{'2':F(5,4)});self.assertEqual(r['common_gain'],{'2':F(-1),'3':F(1)})
 def test_shuffle_constant_source(self):self.assertEqual(measure(code_words(1,True))['common_trigram'],{'2':F(1)})
 def test_mass_preserved(self):self.assertEqual(sum(code_words(F(1,3),True).values()),1)
 def test_scale_invariant(self):self.assertEqual(entropy({'a':2,'b':3}),entropy({'a':F(2,7),'b':F(3,7)}))
 def test_rename(self):
  words=code_words(F(2,3),True);rename=str.maketrans('qroab','abcde');self.assertEqual(measure(words),measure({w.translate(rename):m for w,m in words.items()}))
 def test_invalid_words(self):
  with self.assertRaises(ValueError):measure({'abc':1})
 def test_invalid_p(self):
  for p in (True,-1,F(3,2),.5):
   with self.assertRaises(ValueError):code_words(p)
if __name__=='__main__':unittest.main()