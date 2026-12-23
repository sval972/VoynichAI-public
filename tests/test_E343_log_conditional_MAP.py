import unittest
from math import isnan
from fractions import Fraction as F
from src.statistics.log_conditional_edit_MAP import LogConditionalEditModel,NumericalFitError,NumericalEditLimit,objective_change,logadd,NEG
from tools.E342_conditional_edit_spec import PROFILES,background
class LogMAPTests(unittest.TestCase):
 def model(self):return LogConditionalEditModel(PROFILES['UNIFORM'])
 def test_log_zero_identity(self):self.assertEqual(logadd(NEG,-800),-800);self.assertEqual(logadd(NEG,NEG),NEG)
 def test_early_stop_and_equal_substitution(self):
  p=self.model().posterior('ab','a');self.assertGreater(p['stop_positions'][0],0);self.assertLess(p['expected_consumed_input'],2);self.assertGreater(p['counts']['INTERIOR']['COPY'],0);self.assertGreater(p['counts']['INTERIOR']['SUBSTITUTE'],0)
 def test_whole_word_responsibility(self):
  from math import log,exp
  old=self.model();new,d=old.step([('a','b')],F(1,4),[log(float(background('a','b')))]);r=d['records'][0];self.assertAlmostEqual(r['edit_responsibility'],exp(log(.25)+r['edit_log_probability']-r['mixture_log_probability']));self.assertNotEqual(r['edit_responsibility'],.25)
 def test_endpoint_prior_update(self):
  old=LogConditionalEditModel(PROFILES['ASYMMETRIC']);new,d=old.step([('a','b')],0,[-2.0]);self.assertEqual(new.rows,{r:{k:float(v) for k,v in vals.items()} for r,vals in PROFILES['UNIFORM'].items()});self.assertEqual(d['records'][0]['edit_responsibility'],0)
 def test_typed_cell_limit(self):
  with self.assertRaises(NumericalEditLimit):self.model().posterior('ab','ab',8)
 def test_objective_drop_refusal(self):
  with self.assertRaises(NumericalFitError):objective_change(-10,-10.01)
 def test_tolerated_negative_labeled(self):self.assertTrue(objective_change(-10,-10-1e-11)['tolerated_negative_change'])
 def test_nonfinite_objective_refusal(self):
  for v in (float('nan'),NEG,float('inf')):
   with self.assertRaises(NumericalFitError):objective_change(-10,v)
 def test_bad_parameter_refusal(self):
  for v in (True,0,-1,float('nan'),float('inf')):
   rows={r:dict(x) for r,x in PROFILES['UNIFORM'].items()};rows['INTERIOR']['COPY']=v
   with self.assertRaises(ValueError):LogConditionalEditModel(rows)
 def test_bad_weight_background_records(self):
  for records,w,bg in (([],1,None),([('a','c')],1,None),([('a','b')],.25,None),([('a','b')],True,None),([('a','b')],.25,[float('nan')]),([('a','b')],.25,[1.0])):
   with self.assertRaises(ValueError):self.model().step(records,w,bg)
 def test_zero_mixture_support_refusal(self):
  with self.assertRaises(NumericalFitError):self.model().step([('a','b')],0,[NEG])
 def test_iteration_limits(self):
  for v in (0,65,True,1.5):
   with self.assertRaises(ValueError):self.model().fit([('a','a')],v)
 def test_fixed_iteration_retention(self):
  new,h=self.model().fit([('a','a')],3);self.assertEqual(len(h),3);self.assertEqual([r['iteration'] for r in h],[1,2,3]);self.assertEqual(new.rows,h[-1]['rows'])
 def test_duplicate_frequency(self):
  new,a=self.model().step([('a','a')]);new,b=self.model().step([('a','a'),('a','a')]);self.assertAlmostEqual(b['expected_counts']['INTERIOR']['COPY'],2*a['expected_counts']['INTERIOR']['COPY'])
if __name__=='__main__':unittest.main()
