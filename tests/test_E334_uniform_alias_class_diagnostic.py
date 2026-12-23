import unittest
from fractions import Fraction as F
from src.statistics.grouped_exact_sequence_probability import GroupedExactProfiles as Model
from src.statistics.uniform_alias_class_diagnostic import uniform_alias_class_diagnostic as diagnostic
class AliasDiagnosticTests(unittest.TestCase):
 def test_one_class(self):r=diagnostic(Model(((F(1,2),F(1,2)),),(24,)),(0,));self.assertEqual(r['class_posterior_max'],1);self.assertEqual(r['single_description_posterior_max'],F(1,24));self.assertEqual(r['ties'],(0,))
 def test_identical_ties(self):r=diagnostic(Model(((F(1,2),F(1,2)),)*2,(24,)*2),(0,1));self.assertEqual(r['class_posterior_max'],F(1,2));self.assertEqual(r['single_description_posterior_max'],F(1,48));self.assertEqual(r['ties'],(0,1))
 def test_distinct_denominators(self):r=diagnostic(Model(((F(3,4),F(1,4)),(F(1,3),F(2,3))),(24,24)),(0,));self.assertEqual(r['class_posterior_max'],F(9,13));self.assertEqual(r['ties'],(0,))
 def test_empty(self):r=diagnostic(Model(((F(1,2),F(1,2)),)*48,(24,)*48),());self.assertEqual(r['class_posterior_max'],F(1,48));self.assertEqual(r['single_description_posterior_max'],F(1,1152));self.assertEqual(len(r['ties']),48)
 def test_invalid_alias_threshold_model(self):
  for alias in (True,0,24.0):
   with self.assertRaises(ValueError):diagnostic(Model(((F(1),F()),),(24,)),(),alias_count=alias)
  with self.assertRaises(ValueError):diagnostic(Model(((F(1),F()),)*2,(24,1)),())
  for c in (True,.95,-1,2):
   with self.assertRaises(ValueError):diagnostic(Model(((F(1),F()),),(24,)),(),confidence=c)
  with self.assertRaises(ValueError):diagnostic(None,())
 def test_underflow(self):r=diagnostic(Model(((F(1,2),F(1,2)),(F(1),F())),(24,24)),(0,)*2000);self.assertTrue(r['supported']);self.assertTrue(r['class_confident']);self.assertEqual(r['ties'],(1,));self.assertLess(r['single_description_posterior_max'],F(1,24))
 def test_zero_support(self):r=diagnostic(Model(((F(1),F()),),(24,)),(1,));self.assertFalse(r['supported']);self.assertIsNone(r['class_posterior_max']);self.assertFalse(r['class_confident'])
 def test_relative_confidence_not_unique_key(self):r=diagnostic(Model(((F(99,100),F(1,100)),(F(1,100),F(99,100))),(24,24)),(0,));self.assertEqual(r['class_posterior_max'],F(99,100));self.assertTrue(r['class_confident']);self.assertEqual(r['single_description_posterior_max'],F(99,2400))
