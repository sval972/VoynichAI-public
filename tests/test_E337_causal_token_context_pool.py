import unittest
from fractions import Fraction as F
from itertools import product
from src.statistics.causal_token_edit_probability import CausalTokenEditModel as Edit,EndingContextModel as Ending
from src.statistics.causal_token_context_pool import CausalContextPoolPredictor as Pool
PAIRS=(('',''),('a','a'),('ab','ba'),('ba','b'),('aa','aba'),('b','abb'))
class ContextPoolTests(unittest.TestCase):
 def setUp(self):self.edit=Edit('ab').fit(PAIRS);self.ending=Ending('ab').fit(PAIRS);self.words=('aa','aa','aa','ba','a','b','ab','');self.pool=Pool(self.ending,self.edit,self.words)
 def test_matching_stratum(self):r=self.pool.support('ba');self.assertEqual(r['word_frequencies'],dict(aa=3,ba=1));self.assertEqual(r['pool_occurrences'],4);self.assertEqual(r['previous_length'],2);self.assertEqual(r['previous_ending'],'a')
 def test_actual_parent_included(self):self.assertIn('ba',self.pool.support('ba')['word_frequencies'])
 def test_empty_parent(self):r=self.pool.support('');self.assertTrue(r['matched']);self.assertEqual(r['word_frequencies'],{'':1});self.assertEqual(r['previous_ending'],'$')
 def test_both_fallback(self):r=self.pool.probabilities('aba','ab');self.assertFalse(r['support']['matched']);self.assertEqual(r['LOCAL'],r['ENDING']);self.assertEqual(r['POOL'],r['ENDING']);self.assertIsNone(r['actual_edit'])
 def test_weighted_frequency(self):r=self.pool.probabilities('aa','aa');expected=(3*self.edit.word_probability('aa','aa')+self.edit.word_probability('ba','aa'))/4;self.assertEqual(r['pooled_edit'],expected);self.assertNotEqual(r['pooled_edit'],(self.edit.word_probability('aa','aa')+self.edit.word_probability('ba','aa'))/2)
 def test_mixture_endpoints(self):
  a=Pool(self.ending,self.edit,self.words,0).probabilities('aa','ba');self.assertEqual(a['LOCAL'],a['ENDING']);self.assertEqual(a['POOL'],a['ENDING']);b=Pool(self.ending,self.edit,self.words,1).probabilities('aa','ba');self.assertEqual(b['LOCAL'],b['actual_edit']);self.assertEqual(b['POOL'],b['pooled_edit'])
 def test_singleton_equal_when_actual_same(self):r=self.pool.probabilities('ab','aa');self.assertEqual(r['LOCAL'],r['POOL'])
 def test_unknown_parent_matching_context(self):r=self.pool.probabilities('bb','aa');self.assertTrue(r['support']['matched']);self.assertFalse(r['support']['previous_in_training_pool']);self.assertEqual(r['support']['word_frequencies'],{'ab':1})
 def test_invalid_weights_and_models(self):
  for w in (True,.25,-1,2):
   with self.assertRaises(ValueError):Pool(self.ending,self.edit,self.words,w)
  with self.assertRaises(ValueError):Pool(self.ending,Edit('ab'),self.words)
  with self.assertRaises(ValueError):Pool(self.ending,Edit('abc').fit(PAIRS),self.words)
 def test_invalid_pools(self):
  for words in ((),None,'ab',('c',)):
   with self.assertRaises(ValueError):Pool(self.ending,self.edit,words)
 def test_invalid_queries(self):
  for prev,target in (('c','a'),('a','c'),(None,'a')):
   with self.assertRaises(ValueError):self.pool.probabilities(prev,target)
  with self.assertRaises(ValueError):self.pool.probabilities('a','b',1)
 def test_empty_prefix_normalized(self):
  for prev in ('','a','aa','aba'):
   r=self.pool.probabilities(prev,'',True);self.assertEqual((r['ENDING'],r['LOCAL'],r['POOL']),(1,1,1))
 def test_complete_survival_mass(self):
  for prev in ('aa','aba'):
   for name in ('ENDING','LOCAL','POOL'):
    complete=sum((self.pool.probabilities(prev,''.join(x))[name] for n in range(4) for x in product('ab',repeat=n)),F());survival=sum((self.pool.probabilities(prev,''.join(x),True)[name] for x in product('ab',repeat=4)),F());self.assertEqual(complete+survival,1)
 def test_input_retention(self):words=list(self.words);Pool(self.ending,self.edit,words).probabilities('aa','ba');self.assertEqual(words,list(self.words));self.assertEqual(self.edit.alignments[0]['previous'],'')
