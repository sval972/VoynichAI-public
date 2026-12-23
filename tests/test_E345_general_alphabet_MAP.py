from fractions import Fraction as F
from decimal import localcontext
from math import log
import unittest
from src.statistics.log_conditional_edit_MAP import LogConditionalEditModel
from src.statistics.rational_projected_edit_model import RationalProjectedEditModel
from tools.E345_natural_MAP_spec import ALPHABET,PROFILES,DATASETS,background
from tools.E345_general_path_enumeration import enumerate_posterior
from tools.E345_general_decimal_reference import posterior,rowsD
from tools.E345_independent_natural_MAP_reference import MAP_step_reference
class GeneralAlphabetTests(unittest.TestCase):
 def test_twenty_six_emission_labels(self):
  m=LogConditionalEditModel(PROFILES['UNIFORM'],ALPHABET);p=m.posterior('a','z');self.assertEqual(set(p['counts']['INSERT']),set(ALPHABET));self.assertEqual(set(p['counts']['SUBSTITUTE']),set(ALPHABET))
 def test_unused_letters_have_zero_expected_counts(self):
  p=LogConditionalEditModel(PROFILES['UNIFORM'],ALPHABET).posterior('az','za')
  for r in ('INSERT','SUBSTITUTE'):
   for c in ALPHABET[1:-1]:self.assertEqual(p['counts'][r][c],0)
 def test_empty_parent_closed_form(self):
  m=LogConditionalEditModel(PROFILES['UNIFORM'],ALPHABET)
  for y in ('','z','az'):
   p=F(1,2)
   for c in y:p*=F(1,2)*PROFILES['UNIFORM']['INSERT'][c]
   self.assertAlmostEqual(m.log_probability('',y),log(p),places=12)
 def test_early_stop_count_conservation(self):
  m=LogConditionalEditModel(PROFILES['COPY_HEAVY'],ALPHABET);p=m.posterior('az','a');self.assertAlmostEqual(sum(p['stop_positions'].values()),1);self.assertLess(p['expected_consumed_input'],2)
 def test_exact_oracle(self):
  rows=PROFILES['ASYMMETRIC'];e=enumerate_posterior(rows,'az','za');p=LogConditionalEditModel(rows,ALPHABET).posterior('az','za');self.assertAlmostEqual(p['log_probability'],log(e['probability']),places=12)
 def test_decimal_generic_counts(self):
  with localcontext() as ctx:
   ctx.prec=80;p=posterior(PROFILES['UNIFORM'],'az','za');e=enumerate_posterior(PROFILES['UNIFORM'],'az','za');self.assertAlmostEqual(float(p['probability']),float(e['probability']),places=14);self.assertEqual(set(p['counts']['INSERT']),set(ALPHABET))
 def test_duplicate_responsibilities_and_unseen_priors(self):
  pairs=DATASETS['EMPTY_DUPLICATE'];m=LogConditionalEditModel(PROFILES['UNIFORM'],ALPHABET);logs=[log(background(x,y)) for x,y in pairs];new,detail=m.step(pairs,F(1,4),logs)
  with localcontext() as ctx:
   ctx.prec=80;ref,_=MAP_step_reference(m.rows,pairs,F(1,4),background)
   for r,row in new.rows.items():
    for c,q in row.items():self.assertAlmostEqual(q,float(ref[r][c]),places=11)
  self.assertEqual(detail['records'][1]['edit_responsibility'],detail['records'][2]['edit_responsibility']);self.assertGreater(new.rows['INSERT']['m'],0)
 def test_projection_z_and_uniform_unused_characters(self):
  m=LogConditionalEditModel(PROFILES['UNIFORM'],ALPHABET);p=RationalProjectedEditModel(m.rows,ALPHABET);e=enumerate_posterior(p.projected_rows,'z','az');self.assertEqual(p.word_probability('z','az'),e['probability']);self.assertEqual(len(p.projected_rows['INSERT']),26)
if __name__=='__main__':unittest.main()
