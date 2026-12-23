import unittest
from fractions import Fraction as F
from src.statistics.conditional_edit_expected_counts import ConditionalEditParameters,ExpectedCountLimit
from tools.E342_conditional_edit_spec import PROFILES,background
class ExpectedCountTests(unittest.TestCase):
 def model(self):return ConditionalEditParameters(PROFILES['UNIFORM'])
 def test_empty_one_stop(self):
  p=self.model().posterior('','');self.assertEqual(p['probability'],F(1,2));self.assertEqual(p['counts']['END']['STOP'],1);self.assertEqual(p['expected_consumed_input'],0)
 def test_early_stop_tail_is_possible(self):
  p=self.model().posterior('ab','a');self.assertGreater(p['stop_positions'][0],0);self.assertGreater(p['stop_positions'][1],0);self.assertGreater(p['stop_positions'][2],0);self.assertLess(p['expected_consumed_input'],2)
 def test_equal_substitution_distinct_from_copy(self):
  p=self.model().posterior('a','a');self.assertGreater(p['counts']['INTERIOR']['COPY'],0);self.assertGreater(p['counts']['INTERIOR']['SUBSTITUTE'],0)
 def test_conservation(self):
  p=self.model().posterior('ab','ba');c=p['counts'];self.assertEqual(c['INTERIOR']['STOP']+c['END']['STOP'],1);self.assertEqual(c['INTERIOR']['COPY']+c['INTERIOR']['SUBSTITUTE']+c['INTERIOR']['INSERT']+c['END']['INSERT'],2);self.assertEqual(sum(c['INSERT'].values()),c['INTERIOR']['INSERT']+c['END']['INSERT']);self.assertEqual(sum(c['SUBSTITUTE'].values()),c['INTERIOR']['SUBSTITUTE'])
 def test_standalone_responsibility_one(self):
  new,d=self.model().map_step([('ab','a')]);self.assertEqual(d['records'][0]['edit_responsibility'],1);self.assertGreater(new.stop_lower_bound(),0)
 def test_zero_edit_weight_updates_prior_only(self):
  new,d=ConditionalEditParameters(PROFILES['ASYMMETRIC']).map_step([('a','b')],F(0),[background('a','b')]);self.assertEqual(d['records'][0]['edit_responsibility'],0);self.assertEqual(new.rows,PROFILES['UNIFORM'])
 def test_mixture_responsibility_not_weight(self):
  old=self.model();new,d=old.map_step([('ab','a')],F(1,4),[background('ab','a')]);r=d['records'][0];self.assertEqual(r['edit_responsibility'],r['edit_probability']/4/r['mixture_probability']);self.assertNotEqual(r['edit_responsibility'],F(1,4))
 def test_duplicates_retained(self):
  old=self.model();a,da=old.map_step([('a','a')]);b,db=old.map_step([('a','a'),('a','a')]);self.assertEqual(db['expected_counts']['INTERIOR']['COPY'],2*da['expected_counts']['INTERIOR']['COPY']);self.assertNotEqual(a.rows,b.rows)
 def test_cell_cap_typed_not_probability_zero(self):
  with self.assertRaises(ExpectedCountLimit):self.model().posterior('ab','ab',8)
 def test_float_and_boolean_rejected(self):
  for bad in (0.2,True):
   rows={r:dict(v) for r,v in PROFILES['UNIFORM'].items()};rows['INTERIOR']['COPY']=bad
   with self.assertRaises(ValueError):ConditionalEditParameters(rows)
 def test_zero_or_incomplete_row_rejected(self):
  for row in ({'INSERT':F(1),'STOP':F(0)},{'STOP':F(1)}):
   rows={r:dict(v) for r,v in PROFILES['UNIFORM'].items()};rows['END']=row
   with self.assertRaises(ValueError):ConditionalEditParameters(rows)
 def test_invalid_pair_or_background_refused(self):
  old=self.model()
  for records,w,b in (([],F(1),None),([('a','c')],F(1),None),([('a','b')],F(1,4),None),([('a','b')],F(0),[F(0)])):
   with self.assertRaises(ValueError):old.map_step(records,w,b)
if __name__=='__main__':unittest.main()
