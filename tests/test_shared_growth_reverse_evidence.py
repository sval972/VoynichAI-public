"""Frozen E295 fixtures selected for the new class plus grouping-specific controls."""
import unittest
from fractions import Fraction as F
import test_reverse_open_spelling_evidence as original_fixtures
from src.statistics.shared_growth_reverse_evidence import SharedGrowthReverseEvidence
from src.statistics.reverse_open_spelling_evidence import ReverseOpenSpellingEvidence as OriginalEvidence
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from tools.E295_forward_reference import evidence
# Only this runner's module binding changes; the sealed fixture file is untouched.
original_fixtures.ReverseOpenSpellingEvidence=SharedGrowthReverseEvidence
ReverseEvidenceTests=original_fixtures.ReverseEvidenceTests

class SharedGrowthTests(unittest.TestCase):
 def setUp(self):
  self.counts={'a':7,'b':2,'ab':4,'ba':1,'aab':3};self.source=UnicodeEOSWordSource(self.counts)
  self.case=dict(units=('x','xy','xx'),bound=3,rules=(('a','x'),('ab','xy'),('aba','xx'),('ba','x')),weights=(F(1),F(2),F(3),F(4)),background=F(1,5))
 def model(self,cls):
  c=self.case;return cls(self.source,c['units'],c['bound'],c['rules'],c['weights'],c['background'])
 def test_overlap_history_against_forward(self):
  a=self.model(SharedGrowthReverseEvidence).analyze('xxy');b=evidence('xxy',self.counts,F(1,10),self.case)
  for key in ('evidence','length_posterior','chosen_rules','chosen_background','chosen_literals','context_counts'):self.assertEqual(a[key],b[key])
 def test_strict_growth_state_saving(self):
  a=self.model(SharedGrowthReverseEvidence).analyze('xx',False);b=self.model(OriginalEvidence).analyze('xx',False)
  self.assertEqual(a['evidence'],b['evidence']);self.assertLess(a['growth_states'],b['growth_states']);self.assertEqual(a['action_states'],b['action_states'])
 def test_full_nonuniform_moment_history(self):
  a=self.model(SharedGrowthReverseEvidence).analyze('xxx');b=self.model(OriginalEvidence).analyze('xxx')
  for key in ('evidence','length_posterior','chosen_rules','chosen_background','chosen_literals','context_counts','action_states'):self.assertEqual(a[key],b[key])
 def test_resource_cap_is_not_probability(self):
  for cap in (0,True,-1):
   with self.assertRaises(ValueError):SharedGrowthReverseEvidence(self.source,('x',),3,max_growth_states=cap)

if __name__=='__main__':unittest.main()
