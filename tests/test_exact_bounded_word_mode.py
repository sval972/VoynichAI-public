import unittest
from fractions import Fraction as F
from src.statistics.exact_bounded_word_mode import ExactBoundedWordMode as Mode
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from tools.E301_fixed_word_reference import conditional_probability

class Uniform:
 order=2;alphabet=('a','b')
 def next_probability(self,ctx,c):return F(1,2) if c is None else F(1,4)
class Tiny:
 order=2;alphabet=('a',)
 def next_probability(self,ctx,c):return 1-F(1,10**1000) if c is None else F(1,10**1000)
class WordSearchTests(unittest.TestCase):
 def test_unique_empty(self):
  a=Mode(Uniform(),('x',),2).analyze_bounded_word_mode('');self.assertEqual(a['mode'],'');self.assertEqual(a['winning_joint_mass'],F(1,2))
 def test_no_units_literal_multisymbol(self):
  a=Mode(Uniform(),(),2).analyze_bounded_word_mode('aba');self.assertEqual(a['mode'],'aba');self.assertEqual(a['winning_joint_mass'],F(1,128))
 def test_overlap_units_multiple_actions_forward_sum(self):
  d=Mode(Uniform(),('x','xx'),2,(('a','x'),('ab','xx')),(F(1),F(3)),F(1,5));a=d.analyze_bounded_word_mode('xx')
  for r in a['evaluations']:self.assertEqual(r['channel_probability'],conditional_probability(r['word'],'xx',d.units,2,d.rules,d.weights,d.background))
  self.assertTrue(a['complete'])
 def test_exact_lex_tie_is_not_pruned(self):
  a=Mode(Uniform(),('x',),1,background=F(1)).analyze_bounded_word_mode('xx');self.assertEqual(a['mode'],'aa');self.assertEqual(a['winning_joint_mass'],F(1,128))
 def test_word_sum_differs_from_single_path(self):
  class Skew(Uniform):
   def next_probability(self,ctx,c):return {None:F(1,2),'a':F(1,5),'b':F(3,10)}[c]
  a=Mode(Skew(),('a',),1,(('a','a'),),(F(1),),F(1)).analyze_bounded_word_mode('a');self.assertEqual(a['mode'],'a');self.assertEqual(a['winning_joint_mass'],F(1,10))
 def test_limit_frontier_not_a_mode_or_zero(self):
  a=Mode(Uniform(),('x',),2).analyze_bounded_word_mode('xx',max_expansions=1);self.assertFalse(a['complete']);self.assertIsNone(a['mode']);self.assertIsNone(a['supported']);self.assertIsNone(a['winning_joint_mass']);self.assertTrue(a['search_certificate']['frontier']);self.assertGreaterEqual(a['global_word_joint_mass_upper_bound'],a['exact_optimality_lower_bound'])
 def test_source_mutation_isolation(self):
  s=UnicodeEOSWordSource({'a':2,'b':1});d=Mode(s,('x',),2);a=d.analyze_bounded_word_mode('xx');s.counts[(None,None)]['b']+=999;self.assertEqual(d.analyze_bounded_word_mode('xx'),a)
 def test_positive_exact_underflow_winner(self):
  a=Mode(Tiny(),('x',),1).analyze_bounded_word_mode('xx');self.assertEqual(a['mode'],'aa');self.assertGreater(a['winning_joint_mass'],0);self.assertEqual(float(a['winning_joint_mass']),0.)
 def test_unsupported_complete_not_limited(self):
  a=Mode(Uniform(),('x',),2).analyze_bounded_word_mode('xz');self.assertTrue(a['complete']);self.assertFalse(a['supported']);self.assertEqual(a['winning_joint_mass'],0)
 def test_unicode_literals_and_multi_units(self):
  d=Mode(UnicodeEOSWordSource({'α':2,'ב':3,'αב':4}),('§','§§'),2,(('α','§'),('αב','§§')),(F(2),F(3)),F(1,5));a=d.analyze_bounded_word_mode('§§');self.assertTrue(a['complete']);self.assertTrue(a['supported'])
 def test_nonmatching_rules_affect_denominator(self):
  d=Mode(Uniform(),('x','y'),2,(('a','y'),),(F(9),),F(1,5));self.assertEqual(d._conditional_word_probability('a','x'),F(1,52))
 def test_invalid_query_or_budget_rejected(self):
  d=Mode(Uniform(),('x',),2)
  with self.assertRaises(ValueError):d.analyze_bounded_word_mode(None)
  with self.assertRaises(ValueError):d.analyze_bounded_word_mode('x',0)
