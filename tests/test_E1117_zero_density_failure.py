import unittest
from fractions import Fraction as F
from src.statistics.productive_q_words import WordPrior
from tools.E1112_word_oracle import OraclePrior

class ZeroDensityTests(unittest.TestCase):
    def test_supported_and_unknown_units_match_exactly(self):
        records=[(('q','a'),'INTERIOR'),(('a',),'INTERIOR')]
        prior=WordPrior(records,('a','q','y'),'q');oracle=OraclePrior(prior.snapshot(),'q')
        self.assertGreater(prior.probability(('q','a'),'INTERIOR'),0)
        self.assertEqual(prior.probability(('q','N1'),'INTERIOR'),0)
        self.assertEqual(oracle.probability(('q','N1'),'INTERIOR'),0)
        self.assertEqual(prior.probability(('q','a'),'INTERIOR'),oracle.probability(('q','a'),'INTERIOR'))
    def test_binary_factor_does_not_define_zero_over_zero(self):
        raw=F(0);factor=F(3,2);adjusted=raw*factor
        with self.assertRaises(ZeroDivisionError):_ = adjusted/raw
        self.assertNotEqual(raw,1)
