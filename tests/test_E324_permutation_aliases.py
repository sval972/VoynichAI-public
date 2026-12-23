import unittest
from fractions import Fraction as F
from itertools import permutations
from src.statistics.permutation_source_alias_quotient import *

class Tests(unittest.TestCase):
 def test_empty_orbit(self):self.assertEqual(word_orbit_distribution('','abcd'),{'':F(1)})
 def test_repeated_one_letter(self):self.assertEqual(word_orbit_distribution('aaaa','abcd'),{c*4:F(1,4) for c in 'abcd'})
 def test_two_letter_orbit(self):self.assertEqual(word_orbit_size('abab','abcd'),12);self.assertEqual(len(word_orbit_distribution('abab','abcd')),12)
 def test_three_and_four_letters(self):
  for w in ('abcabc','abcd'):self.assertEqual(word_orbit_size(w,'abcd'),24);self.assertEqual(len(word_orbit_distribution(w,'abcd')),24)
 def test_conjugate_key(self):
  phi={'a':'c','b':'a','c':'d','d':'b'};key=dict(zip('abcd','αβγδ'));new=conjugate_literal_key(key,phi);self.assertTrue(all(new[phi[c]]==key[c] for c in key))
 def test_source_relabel_snapshot(self):
  wc={'a':2,'ab':3};before=dict(wc);self.assertEqual(relabel_word_counts(wc,dict(zip('abcd','dcba'))),{'d':2,'dc':3});self.assertEqual(wc,before)
 def test_joint_mass_conserved(self):
  m={'':F(1,7),'a':F(2,7),'ab':F(4,7)};q=alias_average_word_mass(m,'abcd');self.assertEqual(sum(q.values()),1)
 def test_weighted_pushforward(self):
  m={'aa':F(1,3),'ab':F(2,3)};direct={}
  for p in permutations('abcd'):
   phi=dict(zip('abcd',p))
   for w,n in m.items():v=''.join(phi[c] for c in w);direct[v]=direct.get(v,F())+n/24
  self.assertEqual(alias_average_word_mass(m,'abcd'),direct)
 def test_unequal_alias_multiplicity(self):
  p=candidate_class_posterior((1,1),(1,2));self.assertEqual(p['class_posterior'],(F(1,3),F(2,3)));self.assertEqual(p['single_alias_posterior'],(F(1,3),F(1,3)))
 def test_unsupported_is_unscored(self):
  p=candidate_class_posterior((0,0),(24,24));self.assertFalse(p['supported']);self.assertIsNone(p['class_posterior'])
 def test_exact_underflow(self):
  p=candidate_class_posterior((F(1,10**1000),F(2,10**1000)),(24,24));self.assertEqual(p['class_posterior'],(F(1,3),F(2,3)));self.assertGreater(p['normalizer'],0)
 def test_invalid_alphabets(self):
  for A in ('','aab',('aa','b')):
   with self.assertRaises(ValueError):alphabet_tuple(A)
 def test_invalid_permutations_and_keys(self):
  with self.assertRaises(ValueError):validate_permutation({'a':'a','b':'a'},'ab')
  with self.assertRaises(ValueError):conjugate_literal_key({'a':'x','b':'x'},{'a':'b','b':'a'})
 def test_invalid_mass_or_multiplicity(self):
  for mass in (-1,.5,True):
   with self.assertRaises(ValueError):alias_average_word_mass({'a':mass},'abcd')
  with self.assertRaises(ValueError):candidate_class_posterior((1,1),(0,24))
