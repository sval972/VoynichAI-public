from fractions import Fraction as F
import unittest,importlib.util
from pathlib import Path
from src.statistics.exact_writing_bound_word_mode import ExactWritingBoundWordMode as Mode
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from tools.E314_writing_bound_certificate_audit import first_upper,audit_writing_search
_spec=importlib.util.spec_from_file_location('E314_handbuilt_reference',Path(__file__).with_name('test_E312_search_certificate.py'));_manual=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_manual)

class WritingBoundFixtures(unittest.TestCase):
 def model(self,units=('x',),rules=(),weights=(),bound=2):return Mode(UnicodeEOSWordSource({'a':1,'ab':2,'ba':3}),units,bound,rules,weights,F(1,10))
 def test_unresolved_matching_rule_retained(self):
  d=self.model(rules=(('ab','x'),),weights=(F(3),));self.assertEqual(d._first_action_upper('a',2,'x'),F(16,21))
 def test_confirmed_nonmatching_rule_in_denominator(self):
  d=self.model(('x','y'),(('a','y'),('ab','x')),(F(5),F(3)));self.assertEqual(d._first_action_upper('a',2,'x'),F(16,47))
 def test_rule_too_long_for_word_not_required(self):
  d=self.model(('x','y'),(('a','y'),('ab','x')),(F(5),F(3)));self.assertEqual(d._first_action_upper('a',1,'x'),F(1,62))
 def test_incompatible_possible_rules_overbound(self):
  d=self.model(rules=(('ab','x'),('aa','x')),weights=(F(3),F(4)));self.assertEqual(d._first_action_upper('a',2,'x'),F(36,41));self.assertGreater(d._first_action_upper('a',2,'x'),F(21,26))
 def test_unresolved_nonmatching_rule_can_be_omitted_only_in_upperbound(self):
  d=self.model(('x','y'),(('ab','y'),),(F(99),));self.assertEqual(d._first_action_upper('a',2,'x'),F(1,7));self.assertGreater(d._first_action_upper('a',2,'x'),F(1,502));self.assertEqual(d._conditional_word_probability('ab','x'),F(1,1004))
 def test_literal_background_rule_collision(self):
  d=self.model(('a',),(('a','a'),),(F(1),),1);self.assertEqual(d._first_action_upper('a',1,'a'),F(1));self.assertEqual(d._conditional_word_probability('a','a'),F(1))
 def test_multiunit_prefix_and_independent_subset_maximum(self):
  units=('x','xy');rules=(('a','xy'),('ab','x'));weights=(F(2),F(3));d=self.model(units,rules,weights);c=dict(units=units,rules=rules,weights=weights,bound=2,background=F(1,10));self.assertEqual(d._first_action_upper('a',2,'xy'),first_upper(c,'xy','a',2))
 def test_impossible_first_literal_has_zero_bound(self):
  d=self.model(());self.assertEqual(d._first_action_upper('a',2,'b'),0);a=d.analyze_bounded_word_mode('ba');self.assertEqual(a['mode'],'ba');self.assertTrue(a['complete'])
 def modified_fixture(self):
  wc,c,obs,a=_manual.SearchCertificateFixtures().example();a.pop('strict_source_bound_pruning_only');a['strict_admissible_writing_bound_pruning']=True
  for row in a['search_certificate']['expanded']:row['word_joint_mass_upper_bound']=row.pop('source_word_upper_bound')
  a['search_certificate']['expanded'][1]['word_joint_mass_upper_bound']=[121,432];return wc,c,obs,a
 def test_handbuilt_writing_certificate(self):self.assertEqual(audit_writing_search(*self.modified_fixture())['exact_original_terms'],2)
 def test_wrong_writing_upper_rejected(self):
  wc,c,obs,a=self.modified_fixture();a['search_certificate']['expanded'][1]['word_joint_mass_upper_bound']=[1,100]
  with self.assertRaises(AssertionError):audit_writing_search(wc,c,obs,a)
 def test_omitted_child_rejected(self):
  wc,c,obs,a=self.modified_fixture();a['search_certificate']['expanded'].pop();a['expansions']=1
  with self.assertRaises(AssertionError):audit_writing_search(wc,c,obs,a)
 def test_wrong_scored_mass_rejected(self):
  wc,c,obs,a=self.modified_fixture();a['evaluations'][1]['channel_probability']=[1,100]
  with self.assertRaises(AssertionError):audit_writing_search(wc,c,obs,a)
