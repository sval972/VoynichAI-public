"""Unexecuted exact source-word-mode controls; register before testing."""
import unittest
from fractions import Fraction as F
from src.statistics.exact_one_marker_word_mode import ExactOneMarkerWordMode as Mode
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from tools.E301_fixed_word_reference import conditional_probability

class Uniform:
 order=2;alphabet=('a','b')
 def next_probability(self,ctx,c):return F(1,2) if c is None else F(1,4)
class Skew(Uniform):
 def next_probability(self,ctx,c):return {None:F(1,2),'a':F(1,5),'b':F(3,10)}[c]

class ExactWordModeTests(unittest.TestCase):
 def test_empty_unique_preimage(self):
  a=Mode(Uniform(),('x',),2).analyze_word_mode('');self.assertEqual(a['mode'],'');self.assertEqual(a['winning_joint_mass'],F(1,2))
 def test_unicode_lex_exact_tie(self):
  a=Mode(Uniform(),('x',),2).analyze_word_mode('x');self.assertEqual(a['mode'],'a');self.assertTrue(a['winning_joint_mass']>0)
 def test_word_mode_differs_from_best_writing_path(self):
  d=Mode(Skew(),('a',),1,(('a','a'),),(F(1),),F(1));a=d.analyze_word_mode('a');self.assertEqual(a['mode'],'a');self.assertEqual(a['winning_joint_mass'],F(1,10));self.assertEqual(F(3,10)*F(1,2)*F(1,2),F(3,40));self.assertGreater(F(3,40),F(1,30))
 def test_nested_rules_q_sum_matches_forward(self):
  s=UnicodeEOSWordSource({'a':7,'b':2,'ab':4,'ba':1,'aab':3});rules=(('a','x'),('ab','y'),('aba','x'));weights=(F(2),F(3),F(4));d=Mode(s,('x','y'),3,rules,weights,F(1,5));a=d.analyze_word_mode('x')
  for r in a['candidates']:self.assertEqual(r['channel_probability'],conditional_probability(r['word'],'x',('x','y'),3,rules,weights,F(1,5)))
 def test_equal_rows_different_second_context_not_merged(self):
  class Variable(Uniform):
   def next_probability(self,ctx,c):
    eos=F(9,10) if ctx[0]=='b' else F(1,2);return eos if c is None else (1-eos)/2
  d=Mode(Variable(),('x',),2);g1=d.context_groups['a','a'];g2=d.context_groups['a','b'];self.assertNotEqual(g1,g2);self.assertEqual(d.maxima[1][g1][0],F(1,8));self.assertEqual(d.maxima[1][g2][0],F(9,40))
 def test_source_mutation_isolation(self):
  s=UnicodeEOSWordSource({'a':2,'b':1});d=Mode(s,('x',),2);a=d.analyze_word_mode('x');s.counts[(None,None)]['b']+=999;self.assertEqual(d.analyze_word_mode('x'),a)
 def test_invalid_query_and_unsupported(self):
  d=Mode(Uniform(),('x',),2);self.assertFalse(d.analyze_word_mode('z')['supported'])
  with self.assertRaises(ValueError):d.analyze_word_mode('xx')
 def test_exact_mode_does_not_underflow(self):
  class Tiny:
   order=2;alphabet=('a',)
   def next_probability(self,ctx,c):return 1-F(1,10**1000) if c is None else F(1,10**1000)
  a=Mode(Tiny(),('x',),1).analyze_word_mode('x');self.assertEqual(a['mode'],'a');self.assertTrue(a['winning_joint_mass']>0);self.assertEqual(float(a['winning_joint_mass']),0.)
if __name__=='__main__':unittest.main()
