import unittest
from fractions import Fraction
from collections import Counter
from src.statistics.naibbe_source_paths import ScriptedRandom,decisions,path_mass,plans_for,table_prefix
class SourcePaths(unittest.TestCase):
 def test_shuffle_multiset(self):
  rng=ScriptedRandom([],['b','a']);d=['a','a','b'];rng.shuffle(d);self.assertEqual(d,['b','a','a']);self.assertEqual(Counter(d),Counter(['a','a','b']));rng.finish()
 def test_unavailable_card(self):
  with self.assertRaises(ValueError):ScriptedRandom([],['x']).shuffle(['a'])
 def test_shuffle_refill(self):
  r=ScriptedRandom([],[]);r.shuffle(['a'])
  with self.assertRaises(ValueError):r.shuffle(['a'])
 def test_exhaustion(self):
  with self.assertRaises(ValueError):ScriptedRandom([],[]).random()
 def test_unused(self):
  r=ScriptedRandom([0],[]);r.shuffle(['a'])
  with self.assertRaises(ValueError):r.finish()
 def test_invalid_uniform(self):
  with self.assertRaises(ValueError):ScriptedRandom([1],[]).random()
 def test_final_single(self):self.assertEqual(decisions([{'plaintext':'a'}]),([],Fraction(1)))
 def test_two_singles(self):self.assertEqual(decisions([{'plaintext':'a'},{'plaintext':'a'}]),([0.0,0.0],Fraction(17,1200)))
 def test_bigram(self):self.assertEqual(decisions([{'plaintext':'aa'}]),([.99],Fraction(19,36)))
 def test_bigram_single(self):self.assertEqual(decisions([{'plaintext':'aa'},{'plaintext':'b'}]),([.99,0],Fraction(19,1200)))
 def test_single_bigram(self):self.assertEqual(decisions([{'plaintext':'a'},{'plaintext':'bc'}]),([0,.99,0],Fraction(323,43200)))
 def test_prefix(self):self.assertEqual(table_prefix([{'codes':['prefix_alpha_a','suffix_beta1_b']}]),['alpha','beta1'])
 def test_mass_without_replacement(self):
  p=[{'plaintext':'aa','codes':['prefix_a_a','suffix_a_a']}];self.assertEqual(path_mass(p,{'a':2,'b':1}),Fraction(19,108))
 def test_one_or_two_plan(self):
  choices={'xy':[dict(plaintext='c',ciphertext='xy',codes=['unigram_alpha_c'])],'x':[dict(plaintext='a',ciphertext='x',codes=['unigram_alpha_a'])],'y':[dict(plaintext='b',ciphertext='y',codes=['unigram_alpha_b'])]};p=plans_for('xy',choices);self.assertEqual(set(p),{'ab','c'});self.assertEqual(len(p['c']),1);self.assertEqual(len(p['ab']),2)
 def test_lexical_alias_plan(self):
  choices={'x':[dict(plaintext='a',ciphertext='x',codes=[c]) for c in ('unigram_beta1_a','unigram_alpha_a')]};self.assertEqual(plans_for('x',choices)['a'][0]['codes'],['unigram_alpha_a'])
 def test_no_false_plan(self):self.assertEqual(plans_for('z',{}),{})
if __name__=='__main__':unittest.main()
