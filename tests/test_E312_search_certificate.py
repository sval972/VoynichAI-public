import unittest,copy
from fractions import Fraction as F
from tools.E312_word_search_certificate_audit import audit_search

class SearchCertificateFixtures(unittest.TestCase):
 def example(self):
  c=dict(units=('x',),bound=1,rules=(),weights=(),background=F(1,2));a=dict(maximum_original_length=1,no_evidence_posterior_or_confidence_claim=True,strict_source_bound_pruning_only=True,evaluations=[dict(word='',source_prior=[1,12],channel_probability=[0,1],joint_mass=[0,1]),dict(word='a',source_prior=[121,144],channel_probability=[1,3],joint_mass=[121,432])],exact_optimality_lower_bound=[121,432],incumbent=dict(word='a',joint_mass=[121,432]),search_certificate=dict(expanded=[dict(prefix='',source_prefix_mass=[1,1],source_word_upper_bound=[121,144]),dict(prefix='a',source_prefix_mass=[11,12],source_word_upper_bound=[121,144])],cut=[],frontier=[]),expansions=2,status='COMPLETE_CERTIFIED',complete=True,exact_word_mode=True,mode='a',supported=True,winning_joint_mass=[121,432],global_word_joint_mass_upper_bound=[121,432]);return {'a':1},c,'x',a
 def test_valid_handbuilt_certificate(self):self.assertEqual(audit_search(*self.example())['exact_original_terms'],2)
 def test_false_upper_bound_rejected(self):
  wc,c,obs,a=self.example();a['search_certificate']['expanded'][0]['source_word_upper_bound']=[1,100]
  with self.assertRaises(AssertionError):audit_search(wc,c,obs,a)
 def test_missing_child_rejected(self):
  wc,c,obs,a=self.example();a['search_certificate']['expanded'].pop();a['expansions']=1
  with self.assertRaises(AssertionError):audit_search(wc,c,obs,a)
 def test_wrong_word_mass_rejected(self):
  wc,c,obs,a=self.example();a['evaluations'][1]['channel_probability']=[1,100]
  with self.assertRaises(AssertionError):audit_search(wc,c,obs,a)
