"""All prior scientific controls plus exact immutable-row controls."""
from fractions import Fraction as F
from itertools import product
from dataclasses import FrozenInstanceError
import unittest
import test_shared_growth_reverse_evidence as previous
from src.statistics.compact_source_reverse_evidence import CompactSourceReverseEvidence as Compact
from src.statistics.shared_growth_reverse_evidence import SharedGrowthReverseEvidence as Old
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
previous.original_fixtures.ReverseOpenSpellingEvidence=Compact
previous.SharedGrowthReverseEvidence=Compact
ReverseEvidenceTests=previous.ReverseEvidenceTests
SharedGrowthTests=previous.SharedGrowthTests

class CompactSourceTests(unittest.TestCase):
 def test_identical_rows_and_values_share_immutable_storage(self):
  source=previous.original_fixtures.ConstantSource();d=Compact(source,('x',),2);p=d.probabilities
  self.assertEqual(len(p),21);self.assertEqual(len(p.context_rows),7);self.assertEqual(len(p.rows),1);self.assertEqual(p.unique_fraction_values,2)
  self.assertIs(p[(None,None),'a'],p[('a','b'),'b'])
  with self.assertRaises(TypeError):p.context_rows[(None,None)]=8
  with self.assertRaises(TypeError):p.rows[0][0]=F(1)
  with self.assertRaises(FrozenInstanceError):p.rows=()
 def test_source_mutation_isolation(self):
  s=UnicodeEOSWordSource({'a':3,'b':1,'ab':2});d=Compact(s,('x',),2);old=Old(s,('x',),2);before=d.analyze('xx');self.assertEqual(before,old.analyze('xx'))
  s.counts[(None,None)]['a']+=100;s.alpha=F(100);s.alphabet=('z',);s.alphabet_set={'z'}
  self.assertEqual(d.analyze('xx'),before);self.assertEqual(old.analyze('xx'),before)
 def test_pinned_formula_all_contexts_unicode_and_absent(self):
  s=UnicodeEOSWordSource({'α':2,'ב':3,'αב':4});d=Compact(s,('§',),2);old=Old(s,('§',),2)
  self.assertEqual(d.probabilities.preparation_path,'PINNED_UNICODE_COUNT_ROWS')
  contexts=[(None,None)]+[(None,c) for c in s.alphabet]+list(product(s.alphabet,repeat=2))
  for ctx in contexts:
   for c in (*s.alphabet,None):self.assertEqual(d.probabilities[ctx,c],old.probabilities[ctx,c])
  self.assertEqual(d.EOS_lower_bound,old.EOS_lower_bound);self.assertEqual(d.analyze('§'),old.analyze('§'))
 def test_subclass_overridden_source_uses_generic(self):
  class Alternate(UnicodeEOSWordSource):
   def next_probability(self,ctx,c):return F(1,2) if c is None else F(1,4)
  s=Alternate({'a':1,'b':1});d=Compact(s,('x',),2);old=Old(s,('x',),2)
  self.assertEqual(d.probabilities.preparation_path,'GENERIC_COMPLETE_VALIDATED_ROWS');self.assertEqual(d.analyze('xx'),old.analyze('xx'))
 def test_instance_override_uses_generic(self):
  s=UnicodeEOSWordSource({'a':1,'b':1});s.next_probability=lambda ctx,c:F(1,2) if c is None else F(1,4)
  d=Compact(s,('x',),2);self.assertEqual(d.probabilities.preparation_path,'GENERIC_COMPLETE_VALIDATED_ROWS');self.assertEqual(d.analyze('x'),Old(s,('x',),2).analyze('x'))
 def test_foreign_counts_and_inexact_transition_rejected(self):
  s=UnicodeEOSWordSource({'a':1,'b':1});s.counts[(None,None)]['z']=1
  for cls in (Compact,Old):
   with self.assertRaises(ValueError):cls(s,('x',),2)
  class FloatSource(previous.original_fixtures.ConstantSource):
   def next_probability(self,ctx,c):return .5 if c is None else .25
  for cls in (Compact,Old):
   with self.assertRaises(ValueError):cls(FloatSource(),('x',),2)
if __name__=='__main__':unittest.main()
