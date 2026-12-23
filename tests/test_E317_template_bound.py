from fractions import Fraction as F
from pathlib import Path
import unittest,importlib.util
from src.statistics.exact_template_bound_word_mode import ExactTemplateBoundWordMode as Mode,WordTemplateResourceLimit
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from tools.E301_fixed_word_reference import conditional_probability
from tools.E317_template_bound_reference import enumerate_templates,template_key
from tools.E317_template_certificate_audit import audit_template_search
_spec=importlib.util.spec_from_file_location('E317_handbuilt_reference',Path(__file__).with_name('test_E314_writing_bound.py'));_manual=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_manual)

class Uniform:
 order=2;alphabet=('a','b')
 def next_probability(self,ctx,c):return F(1,2) if c is None else F(1,4)

class TemplateFixtures(unittest.TestCase):
 def model(self,units=('x',),rules=(),weights=(),bound=2,**kwargs):return Mode(Uniform(),units,bound,rules,weights,F(1,10),**kwargs)
 def test_unique_literal_template_complete_word(self):
  d=self.model();templates=d._templates_for('aba');self.assertEqual(len(templates),1);self.assertEqual(templates[0]['pattern'],tuple('aba'));a=d.analyze_bounded_word_mode('aba');self.assertEqual(a['mode'],'aba');self.assertEqual(a['expansions'],4)
 def test_overlapping_multiunit_full_label_cover(self):
  d=self.model(('x','xx'),(('a','x'),('ab','xx')),(F(1),F(3)));c=dict(units=d.units,bound=2,rules=d.rules,weights=d.weights,background=d.background);self.assertEqual({template_key(t) for t in d._templates_for('xx')},{template_key(t) for t in enumerate_templates(d.alphabet,c,'xx')})
 def test_chosen_and_nonmatching_rule_weights_in_denominator(self):
  d=self.model(('x','y'),(('a','x'),('a','y')),(F(5),F(7)));p=F(1,4);u=d._template_word_upper('a',(None,'a'),p,1,'x');self.assertEqual(u,F(17,352))
 def test_sum_maxima_is_bound_not_a_word_mass(self):
  class Skew(Uniform):
   def next_probability(self,ctx,c):return {None:F(1,2),'a':F(1,5),'b':F(3,10)}[c]
  d=Mode(Skew(),('a',),1,(('a','a'),),(F(1),),F(1));u=d._template_word_upper('',(None,None),F(1),1,'a');a=d.analyze_bounded_word_mode('a');self.assertGreater(u,a['winning_joint_mass']);self.assertEqual(a['mode'],'a');self.assertEqual(a['winning_joint_mass'],F(1,10))
 def test_proper_eos_positive_underflow_template_mass(self):
  class Tiny:
   order=2;alphabet=('a',)
   def next_probability(self,ctx,c):return 1-F(1,10**1000) if c is None else F(1,10**1000)
  d=Mode(Tiny(),('x',),1);d._ensure_kernels(2);u=d._template_word_upper('',(None,None),F(1),2,'xx');self.assertGreater(u,0);self.assertEqual(float(u),0.);self.assertEqual(d.analyze_bounded_word_mode('xx')['winning_joint_mass'],u)
 def test_incompatible_prefix_has_zero_template_bound(self):
  d=self.model();d._ensure_kernels(6);self.assertEqual(d._template_word_upper('abb',('b','b'),F(1,64),6,'aba'),0)
 def test_template_limit_is_explicit_unscored(self):
  d=self.model(max_templates=1)
  with self.assertRaises(WordTemplateResourceLimit) as caught:d.analyze_bounded_word_mode('x')
  self.assertEqual(caught.exception.counts['complete_templates'],2)
  with self.assertRaises(ValueError):self.model(max_templates=0)
  with self.assertRaises(ValueError):self.model(max_template_states=False)
  with self.assertRaises(WordTemplateResourceLimit):self.model(max_template_states=1).analyze_bounded_word_mode('x')
 def test_full_terminal_prefix_bound_matches_exact_pathsum(self):
  d=self.model(('x','xx'),(('a','x'),('aa','x'),('ab','xx')),(F(1,4),F(2),F(3)));d._ensure_kernels(4);word='abab';p=F(1,256);u=d._template_word_upper(word,('a','b'),p,4,'xx');q=conditional_probability(word,'xx',d.units,2,d.rules,d.weights,d.background);self.assertEqual(u,d._word_prior(word)*q)
 def example(self):
  wc,c,obs,a=_manual.WritingBoundFixtures().modified_fixture();a['search_certificate']['expanded'][0]['word_joint_mass_upper_bound']=[121,432];return wc,c,obs,a
 def test_handbuilt_template_certificate(self):self.assertEqual(audit_template_search(*self.example())['exact_original_terms'],2)
 def test_wrong_template_bound_rejected(self):
  wc,c,obs,a=self.example();a['search_certificate']['expanded'][0]['word_joint_mass_upper_bound']=[1,100]
  with self.assertRaises(AssertionError):audit_template_search(wc,c,obs,a)
 def test_missing_child_rejected(self):
  wc,c,obs,a=self.example();a['search_certificate']['expanded'].pop();a['expansions']=1
  with self.assertRaises(AssertionError):audit_template_search(wc,c,obs,a)
 def test_wrong_word_mass_rejected(self):
  wc,c,obs,a=self.example();a['evaluations'][1]['channel_probability']=[1,100]
  with self.assertRaises(AssertionError):audit_template_search(wc,c,obs,a)
