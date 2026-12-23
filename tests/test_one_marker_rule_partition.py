"""Unexecuted one-marker complete reference qualification fixtures."""
import unittest
from fractions import Fraction as F
from src.statistics.one_marker_rule_partition import OneMarkerRulePartition as Partition,OneMarkerPartitionNumericalError
from tools.E295_forward_reference import evidence

class OneMarkerPartitionTests(unittest.TestCase):
 def setUp(self):self.wc={'a':7,'b':2,'ab':4,'ba':1,'aab':3}
 def assert_reference(self,wc,case,raw):
  d=Partition(wc,case['units'],case['bound'],case['rules'],case['weights'],case['background']);a=d.analyze(raw);b=evidence(raw,wc,F(1,10),case);self.assertEqual(a['supported'],b['supported']);self.assertAlmostEqual(a['evidence'],float(b['evidence']),delta=1e-10)
  for key in ('chosen_rules','chosen_background'):
   for x,y in zip(a[key],b[key]):self.assertAlmostEqual(x,float(y),delta=1e-10)
  self.assertAlmostEqual(a['chosen_literals'],float(b['chosen_literals']),delta=1e-10)
 def test_nested_prefixes_and_nonmatching_rules(self):
  case=dict(units=('x','xy','y'),bound=3,rules=(('a','x'),('ab','xy'),('aba','y'),('ba','x')),weights=(F(1),F(2),F(3),F(4)),background=F(1,5));self.assert_reference(self.wc,case,'x')
 def test_same_spelling_different_labels(self):
  d=Partition(self.wc,('x','y'),2,(('a','x'),('a','y')),(F(1),F(4)));self.assertTrue(any(mask==(0,1) for n,mask in d.partitions));self.assert_reference(self.wc,dict(units=('x','y'),bound=2,rules=(('a','x'),('a','y')),weights=(F(1),F(4)),background=F(1,1000)),'x')
 def test_three_way_collision(self):self.assert_reference({'a':1},dict(units=('a',),bound=1,rules=(('a','a'),),weights=(F(2),),background=F(1)),'a')
 def test_unicode_and_empty(self):
  case=dict(units=('§','§§'),bound=2,rules=(('α','§'),('αב','§§')),weights=(F(2),F(3)),background=F(1,5));self.assert_reference({'α':2,'ב':3,'αב':4},case,'α');self.assert_reference({'α':2,'ב':3,'αב':4},case,'')
 def test_unsupported_and_long_query(self):
  d=Partition(self.wc,('x',),2);self.assertFalse(d.analyze('z')['supported'])
  with self.assertRaises(ValueError):d.analyze('xx')
 def test_invalid_models(self):
  for update in (dict(bound=True),dict(units=('x','x')),dict(rules=(('z','x'),)),dict(background=.001),dict(alpha=F()),dict(rules=(('a','x'),('a','x')))):
   args=dict(word_counts=self.wc,units=('x',),bound=2);args.update(update)
   with self.assertRaises(ValueError):Partition(**args)
 def test_positive_background_underflow_is_failure(self):
  d=Partition({'a':1},('x',),1,background=F(1,10**1000))
  with self.assertRaises(OneMarkerPartitionNumericalError):d.analyze('x')
 def test_complete_length_mass_partition(self):
  d=Partition(self.wc,('x','y'),3,(('a','x'),('aba','y')))
  for n in range(1,4):self.assertAlmostEqual(sum(p for (k,mask),p in d.partitions.items() if k==n),d.stop[n][2],delta=1e-12)
if __name__=='__main__':unittest.main()
