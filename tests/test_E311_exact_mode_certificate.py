from fractions import Fraction as F
import unittest,copy
from tools.E311_exact_mode_certificate_audit import audit_certificate

class CertificateFixtures(unittest.TestCase):
 def example(self):
  # A single-symbol positive proper source; no producer import or execution.
  wc={'a':1};c=dict(units=('x',),bound=1,rules=(),weights=(),background=F(1,2));rows=[[[11,12],[1,12]],[[1,12],[11,12]],[[1,2],[1,2]]]
  cert=dict(alphabet=['a'],tokens=['a',None],rows=rows,contexts=[dict(context=[None,None],row=0,group=0),dict(context=[None,'a'],row=1,group=1),dict(context=['a','a'],row=2,group=2)],representatives=[[None,None],[None,'a'],['a','a']],maxima=[[[[1,12],''],[[11,12],''],[[1,2],'']],[[[121,144],'a'],[[1,24],'a'],[[1,4],'a']]],group_modes=[dict(length=1,mask=[],mass=[121,144],word='a')])
  analyses=[dict(observation='x',analysis=dict(mode='a',supported=True,winning_joint_mass=[121,432],candidates=[dict(word='a',source_prior=[121,144],channel_probability=[1,3],joint_mass=[121,432])],exact_word_mode=True,no_evidence_or_posterior_claim=True))]
  return wc,c,cert,analyses
 def test_valid_complete_certificate(self):
  wc,c,cert,a=self.example();v=audit_certificate(wc,c,cert,a,True);self.assertEqual(v['exact_original_terms'],2)
 def test_tampered_source_row_rejected(self):
  wc,c,cert,a=self.example();cert['rows'][0]=[[1,2],[1,2]]
  with self.assertRaises(AssertionError):audit_certificate(wc,c,cert,a)
 def test_tampered_bellman_tail_rejected(self):
  wc,c,cert,a=self.example();cert['maxima'][1][0][1]='b'
  with self.assertRaises(AssertionError):audit_certificate(wc,c,cert,a)
 def test_missing_group_or_wrong_word_mass_rejected(self):
  wc,c,cert,a=self.example();cert['group_modes']=[]
  with self.assertRaises(AssertionError):audit_certificate(wc,c,cert,a)
  wc,c,cert,a=self.example();a[0]['analysis']['winning_joint_mass']=[1,100]
  with self.assertRaises(AssertionError):audit_certificate(wc,c,cert,a)
