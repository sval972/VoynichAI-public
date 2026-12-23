import unittest
from fractions import Fraction as F
from src.statistics.rational_projected_edit_model import RationalProjectedEditModel,RowProjectionError
from tools.E342_conditional_edit_spec import PROFILES
class ProjectionTests(unittest.TestCase):
 def rows(self):return {r:{k:float(v) for k,v in vals.items()} for r,vals in PROFILES['UNIFORM'].items()}
 def test_exact_normalization(self):
  m=RationalProjectedEditModel(self.rows());self.assertTrue(all(sum(v.values(),F())==1 for v in m.projected_rows.values()));self.assertGreater(m.stop_lower_bound(),0)
 def test_projection_ratio_receipt(self):
  m=RationalProjectedEditModel(self.rows());r=m.projection_receipt['INTERIOR'];self.assertEqual(r['projected_over_raw_ratio'],1/r['raw_row_sum']);self.assertEqual(m.projected_rows['INTERIOR']['COPY'],r['raw_rational_values']['COPY']*r['projected_over_raw_ratio'])
 def test_generated_empty_word(self):self.assertEqual(RationalProjectedEditModel(self.rows()).word_probability('',''),F(1,2))
 def test_no_refitting(self):
  with self.assertRaises(ValueError):RationalProjectedEditModel(self.rows()).fit([('a','b')])
 def test_unacceptable_projection_typed(self):
  rows=self.rows();rows['INTERIOR']['COPY']+=1e-5
  with self.assertRaises(RowProjectionError):RationalProjectedEditModel(rows)
 def test_nonfinite_or_nonpositive_refused(self):
  for v in (0.0,-1.0,float('nan'),float('inf'),True,F(1,5)):
   rows=self.rows();rows['INTERIOR']['COPY']=v
   with self.assertRaises(ValueError):RationalProjectedEditModel(rows)
 def test_missing_category_refused(self):
  rows=self.rows();del rows['END']['STOP']
  with self.assertRaises(ValueError):RationalProjectedEditModel(rows)
 def test_early_stop_and_equal_substitution_supported(self):self.assertGreater(RationalProjectedEditModel(self.rows()).word_probability('ab','a'),F(0))
if __name__=='__main__':unittest.main()
