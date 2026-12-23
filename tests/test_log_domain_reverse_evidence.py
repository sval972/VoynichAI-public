"""Unexecuted numerical correctness fixtures; register before running."""
import unittest
from fractions import Fraction as F
from math import log,exp,inf,isfinite
from src.statistics.log_domain_reverse_evidence import LogDomainReverseEvidence as Decoder,LogEvidenceNumericalError,rational_log,logadd,_ConditionalMoment
from src.statistics.compact_source_reverse_evidence import CompactSourceReverseEvidence as Exact
from src.statistics.open_vocabulary_channel_decoder import UnicodeEOSWordSource
from src.statistics.reverse_open_spelling_evidence import ReverseEvidenceResourceLimit

class SingleSource:
 order=2;alphabet=('a',)
 def next_probability(self,ctx,c):return F(9,10) if c is None else F(1,10)
class ExtremeSource(SingleSource):
 p=F(1,10**1000)
 def next_probability(self,ctx,c):return 1-self.p if c is None else self.p

class LogDomainTests(unittest.TestCase):
 def test_empty_boundary(self):
  r=Decoder(SingleSource(),('x',),2).analyze('');self.assertTrue(r['supported']);self.assertAlmostEqual(r['log_evidence'],log(.9),places=13);self.assertEqual(r['length_posterior'],{0:1.});self.assertEqual(r['context_counts'],{})
 def test_long_literal_underflow_preserves_support(self):
  r=Decoder(SingleSource(),(),1,max_states=1000,max_growth_states=1000).analyze('a'*400);self.assertTrue(r['supported']);self.assertEqual(r['evidence_display'],0.);self.assertTrue(r['evidence_display_underflow']);self.assertAlmostEqual(r['log_evidence'],400*log(.1)+log(.9),delta=1e-10);self.assertEqual(r['chosen_literals'],400.);self.assertEqual(r['length_posterior'],{400:1.})
 def test_extreme_rational_without_float_conversion(self):
  r=Decoder(ExtremeSource(),(),1).analyze('aa');self.assertTrue(isfinite(r['log_evidence']));self.assertTrue(r['evidence_display_underflow']);self.assertAlmostEqual(r['log_evidence'],-2000*log(10),delta=1e-10)
 def test_three_way_collision_and_counts(self):
  s=UnicodeEOSWordSource({'a':1});d=Decoder(s,('a',),1,(('a','a'),),(F(2),),F(1));r=d.analyze('a');o=Exact(s,('a',),1,(('a','a'),),(F(2),),F(1)).analyze('a');self.assertAlmostEqual(r['log_evidence'],log(float(o['evidence'])),delta=1e-10)
  for k in ('chosen_rules','chosen_background'):
   for a,b in zip(r[k],o[k]):self.assertAlmostEqual(a,float(b),delta=1e-10)
 def test_unicode_short_boundary(self):
  s=UnicodeEOSWordSource({'α':2,'ב':3,'αב':4});d=Decoder(s,('§','§§'),2,(('αב','§§'),),(F(3),));o=Exact(s,('§','§§'),2,(('αב','§§'),),(F(3),)).analyze('§§');r=d.analyze('§§');self.assertAlmostEqual(r['log_evidence'],log(float(o['evidence'])),delta=1e-10)
 def test_no_support_completed_not_underflow(self):
  r=Decoder(SingleSource(),('x',),2).analyze('z');self.assertFalse(r['supported']);self.assertIsNone(r['log_evidence']);self.assertFalse(r['evidence_display_underflow']);self.assertEqual(r['length_posterior'],{})
 def test_evidence_only_same_counts(self):
  d=Decoder(UnicodeEOSWordSource({'a':7,'b':2,'ab':4}),('x','xx'),2,(('ab','x'),));a=d.analyze('xx');b=d.analyze('xx',False)
  for k in ('action_states','growth_states','supported'):self.assertEqual(a[k],b[k])
  self.assertAlmostEqual(a['log_evidence'],b['log_evidence'],delta=1e-10)
 def test_source_mutation_isolation(self):
  s=UnicodeEOSWordSource({'a':2,'b':1});d=Decoder(s,('x',),2);before=d.analyze('xx');s.counts[(None,None)]['b']+=1000;self.assertEqual(d.analyze('xx'),before)
 def test_resource_limit_remains_exception(self):
  with self.assertRaises(ReverseEvidenceResourceLimit):Decoder(SingleSource(),('x',),2,max_states=1).analyze('x')
 def test_positive_normalized_exact_sources_only(self):
  class Bad(SingleSource):
   def next_probability(self,ctx,c):return .5
  with self.assertRaises(ValueError):Decoder(Bad(),('x',),2)
 def test_logadd_identity_and_extreme_imbalance(self):
  self.assertEqual(logadd(-inf,0.),0.);self.assertEqual(logadd(-inf,-inf),-inf);self.assertAlmostEqual(logadd(0.,0.),log(2),places=15);self.assertEqual(logadd(0.,-10000.),0.)
 def test_nonfinite_values_rejected(self):
  for x in (inf,float('nan')):
   with self.assertRaises(LogEvidenceNumericalError):logadd(0.,x)
  with self.assertRaises(LogEvidenceNumericalError):rational_log(F())
 def test_conditional_moment_persistent_alias_isolation(self):
  a=_ConditionalMoment(0.,{('L',0):1.});b=a.scaled(-1.);c=a.action(-2.,(1,()),literal=True);b.add(c);self.assertEqual(a.events,{('L',0):1.});self.assertEqual(c.events[('L',0)],2.)
 def test_overlapping_emissions_all_nonmatching_rules(self):
  s=UnicodeEOSWordSource({'a':3,'b':2,'aba':1});args=(s,('x','xx','xy'),3,(('a','x'),('aba','xx'),('ba','xy')),(F(1),F(2),F(3)),F(1,5));a=Decoder(*args).analyze('xxy');b=Exact(*args).analyze('xxy');self.assertAlmostEqual(a['log_evidence'],log(float(b['evidence'])),delta=1e-10);self.assertEqual((a['action_states'],a['growth_states']),(b['action_states'],b['growth_states']))
if __name__=='__main__':unittest.main()
