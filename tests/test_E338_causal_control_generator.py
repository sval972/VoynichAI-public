import unittest,random
from fractions import Fraction as F
from src.statistics.causal_control_generator import exact_choice,generate_character_word,generate_edit_word,ControlGenerationLimit
from tools.E338_causal_mechanism_spec import *
class FixedDraw:
 def __init__(self,draws):self.draws=iter(draws)
 def randrange(self,n):x=next(self.draws);assert 0<=x<n;return x
class CausalGeneratorTests(unittest.TestCase):
 def test_exact_integer_bins(self):
  row={'a':F(1,3),'b':F(2,3)};self.assertEqual([exact_choice(FixedDraw([i]),row)[0] for i in range(3)],['a','b','b'])
 def test_invalid_categorical_rows(self):
  for row in ({},{'a':.5,'b':.5},{'a':True},{'a':F(2)},{'a':F(-1),'b':F(2)}):
   with self.assertRaises(ValueError):exact_choice(random.Random(1),row)
 def test_empty_and_ending_first(self):
  self.assertEqual(generate_character_word(FixedDraw([4]),'ab',RAW_ROW)[0],'');self.assertEqual(generate_character_word(FixedDraw([6,4]),'ab',RAW_ROW,ENDING_ROWS['a'])[0],'a')
 def test_character_limit_is_failure(self):
  with self.assertRaises(ControlGenerationLimit):generate_character_word(FixedDraw([0,0]),'ab',RAW_ROW,max_length=1)
  with self.assertRaises(ControlGenerationLimit):generate_character_word(FixedDraw([0]),'ab',RAW_ROW,max_actions=1)
 def test_empty_input_edit_stop(self):self.assertEqual(generate_edit_word(FixedDraw([1]),'ab','',EDIT_ROWS,EMISSION_ROWS)[0],'')
 def test_copy_and_early_stop(self):
  self.assertEqual(generate_edit_word(FixedDraw([0,1]),'ab','a',EDIT_ROWS,EMISSION_ROWS)[0],'a');self.assertEqual(generate_edit_word(FixedDraw([99]),'ab','ab',EDIT_ROWS,EMISSION_ROWS)[0],'')
 def test_deletion_substitution_insertion(self):
  self.assertEqual(generate_edit_word(FixedDraw([84,1]),'ab','a',EDIT_ROWS,EMISSION_ROWS)[0],'');self.assertEqual(generate_edit_word(FixedDraw([90,1,1]),'ab','a',EDIT_ROWS,EMISSION_ROWS)[0],'b');self.assertEqual(generate_edit_word(FixedDraw([95,0,99]),'ab','a',EDIT_ROWS,EMISSION_ROWS)[0],'a')
 def test_edit_limit_and_invalid_structure(self):
  with self.assertRaises(ControlGenerationLimit):generate_edit_word(FixedDraw([0,0]),'ab','aa',EDIT_ROWS,EMISSION_ROWS,max_length=1)
  with self.assertRaises(ValueError):generate_edit_word(random.Random(1),'ab','a',{'END':EDIT_ROWS['END']},EMISSION_ROWS)
 def test_normalized_positive_stop_and_replay(self):
  for row in [RAW_ROW,*ENDING_ROWS.values(),*EDIT_ROWS.values(),*EMISSION_ROWS.values()]:self.assertEqual(sum(row.values(),F()),1)
  self.assertTrue(all(row['STOP']>0 for row in EDIT_ROWS.values()));a=generate_edit_word(random.Random(42),'ab','abba',EDIT_ROWS,EMISSION_ROWS);b=generate_edit_word(random.Random(42),'ab','abba',EDIT_ROWS,EMISSION_ROWS);self.assertEqual(a,b)
 def test_inputs_unchanged(self):
  before=repr((RAW_ROW,ENDING_ROWS,EDIT_ROWS,EMISSION_ROWS));generate_character_word(random.Random(2),'ab',RAW_ROW);generate_edit_word(random.Random(3),'ab','ab',EDIT_ROWS,EMISSION_ROWS);self.assertEqual(repr((RAW_ROW,ENDING_ROWS,EDIT_ROWS,EMISSION_ROWS)),before)
