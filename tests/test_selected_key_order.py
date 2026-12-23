import unittest,random
from fractions import Fraction
from itertools import permutations
from src.statistics.selected_key_order import validate_key,rotate,selected,candidates,orders
from src.models.known_key_context import WordModel
from src.statistics.context_score import unigram_product
class SelectedKeyOrderTests(unittest.TestCase):
 def test_invalid_keys(self):
  for k in [[0,0],[0],[True,0],[-1,0]]:
   with self.assertRaises(ValueError):validate_key(k,2)
 def test_rotation_bijection(self):
  for k in permutations(range(4)):self.assertEqual(sorted(rotate(k)),list(range(4)));self.assertTrue(all(a!=b for a,b in zip(k,rotate(k))))
 def test_selection_ties(self):
  a=[dict(start=3,final_score=8),dict(start=1,final_score=8),dict(start=0,final_score=7)];self.assertEqual(selected(a)['start'],1)
 def test_cipher_candidates(self):
  a=['a','b'];key=[1,0];lex={'ab':['ba','ab'],'aa':['aa']};self.assertEqual(candidates('\ue000\ue001',a,key,lex),['ab','ba']);self.assertEqual(candidates('\ue000\ue000',a,key,lex),['<UNK>'])
 def test_invalid_cipher(self):
  with self.assertRaises(ValueError):candidates('plaintext',['a'],[0],{})
 def test_length_orders(self):
  rs=[dict(lengths=[1,2,1,3,2])]
  for rep in range(100):
   p=orders(rs,'EN_LETTERS','LENGTH',rep)[0];self.assertEqual(sorted(p),list(range(5)));self.assertEqual([rs[0]['lengths'][i] for i in p],rs[0]['lengths'])
 def test_reference_seed(self):
  r=[dict(lengths=[1]*5),dict(lengths=[2]*3)];rng=random.Random(970000+10000+17);expected=[]
  for x in r:p=list(range(len(x['lengths'])));rng.shuffle(p);expected.append(p)
  self.assertEqual(orders(r,'EN_LETTERS','ALL',17),expected)
 def test_unigram_order_invariance(self):
  m=WordModel([['a','b','a']]);cs=[['a','b'],['<UNK>'],['a']];u=unigram_product(m,cs)
  for p in permutations(range(3)):self.assertEqual(unigram_product(m,[cs[i] for i in p]),u)
 def test_zero_reference_identity(self):
  for family in ['ALL','LENGTH']:self.assertEqual(orders([dict(lengths=[1,2,3])],'HE_FINAL',family,0),[[0,1,2]])
