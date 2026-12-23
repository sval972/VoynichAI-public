import unittest
from fractions import Fraction as F
from tools.E316_model_ambiguity import exact_join,log_join
from src.statistics.log_domain_reverse_evidence import rational_log

class JoinFixtures(unittest.TestCase):
 def test_exact_conditional(self):
  a=exact_join(F(2,9),F(5,9));self.assertEqual(a['maximum_word_posterior'],F(2,5));self.assertEqual(a['conditional_optimal_decision_error'],F(3,5))
 def test_unsupported_not_conditional_zero(self):
  a=exact_join(F(),F());self.assertFalse(a['supported']);self.assertIsNone(a['maximum_word_posterior'])
 def test_numerator_and_evidence_underflow_but_ratio_supported(self):
  tiny=F(1,10**1000);a=log_join(tiny,rational_log(3*tiny));self.assertEqual(float(tiny),0.);self.assertTrue(a['supported']);self.assertAlmostEqual(a['maximum_word_posterior_display'],1/3,places=10)
 def test_invalid_exact_join_rejected(self):
  with self.assertRaises(ValueError):exact_join(F(1),F(1,2))
  with self.assertRaises(ValueError):exact_join(F(),F(1))
