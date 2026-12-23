import unittest,random
from collections import Counter
from fractions import Fraction as F
from tools.E212_context_helpers import normalize23,group_roles,paragraph,counts,odds,TracedRandom,exact_distance,LETTERS,seed
class ContextMessageTests(unittest.TestCase):
 def test_normalization(self):self.assertEqual(normalize23('jkw'),'icuu')
 def test_nonascii_rejected(self):
  with self.assertRaises(ValueError):normalize23('é')
 def test_nonstring_rejected(self):
  with self.assertRaises(ValueError):normalize23(7)
 def test_uppercase_rejected(self):
  with self.assertRaises(ValueError):normalize23('A')
 def test_counts_no_cross_paragraph(self):
  c=counts(['ab','ba']);self.assertEqual((c['total'],c['pairs']['ab'],c['pairs']['ba'],c['pairs']['bb']),(4,1,1,0))
 def test_start_normalized_odds(self):
  a,_=odds(counts(['aaa','b']),'bigram');self.assertEqual(sum(a.values()),F(23))
 def test_transition_normalized_odds(self):
  _,b=odds(counts(['aba','aaa']),'bigram')
  for a in LETTERS:self.assertEqual(sum(b[a,d] for d in LETTERS),F(23))
 def test_unigram_independent_previous(self):
  a,b=odds(counts(['ab']),'unigram');self.assertTrue(all(b[x,y]==a[y] for x in LETTERS for y in LETTERS))
 def test_uniform(self):
  a,b=odds(counts(['aba']),'uniform');self.assertEqual(set(a.values())|set(b.values()),{F(1)})
 def test_empty_counts_laplace_uniform(self):
  a,b=odds(counts([]),'bigram');self.assertEqual(set(a.values())|set(b.values()),{F(1)})
 def test_bad_score(self):
  with self.assertRaises(ValueError):odds(counts(['a']),'rescue')
 def test_group_order_independent(self):
  gs=[dict(language='LA',group=str(i),usage='fit') for i in range(1,23)];self.assertEqual(group_roles(gs,'LA'),group_roles(list(reversed(gs)),'LA'));self.assertNotIn('16',group_roles(gs,'LA')['context_fit']+group_roles(gs,'LA')['message_probe'])
 def test_roles_disjoint(self):
  gs=[dict(language='EN',group=str(i),usage='fit') for i in range(20)];r=group_roles(gs,'EN');self.assertFalse(set(r['context_fit'])&set(r['message_probe']));self.assertEqual((len(r['context_fit']),len(r['message_probe'])),(15,5))
 def test_paragraph_exclusions(self):
  s=[dict(kind='word',eligible=True,target='kw',token_id='1'),dict(kind='word',eligible=False,target='z',token_id='2')];self.assertEqual(paragraph(dict(spans=s)),('cuu',['1']))
 def test_trace_random(self):
  r=TracedRandom(seed('fixture'));s=random.Random(seed('fixture'));self.assertEqual(r.random(),s.random());a=list('abb');b=a.copy();r.shuffle(a);s.shuffle(b);self.assertEqual(a,b);self.assertEqual(Counter(r.trace[-1]['before']),Counter(r.trace[-1]['after']))
 def test_distance(self):self.assertEqual((exact_distance('ab','ab'),exact_distance('aa','a'),exact_distance('abc','axc'),exact_distance('','ab')),(0,1,1,2))
if __name__=='__main__':unittest.main()
