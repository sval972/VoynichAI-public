from fractions import Fraction as F
import unittest

from tools import E1186 as study


class MatchedLengthTests(unittest.TestCase):
    def test_narrowing_at_equal_mean_and_expected_event_counts(self):
        s = study.NEUTRAL
        a, b, c, w = ('SPACE', 'q', 1), ('q', 'q', 2), ('q', 'q', 3), ('q', 'SPACE', 0)
        graph = {s: {('q', False): (F(1), a)}, a: {('q', False): (F(1), b)},
                 b: {('q', False): (F(1, 2), c), ('q', True): (F(1, 2), w)},
                 c: {('q', True): (F(1), w)}, w: {('q', True): (F(1), w)}}
        result = study.calculate(graph, False, None, lambda: None)
        self.assertEqual(result['summary']['mean'], '7/2')
        self.assertEqual(result['summary']['source_variance'], '1/4')
        self.assertEqual(result['summary']['counter_free_variance'], '3/4')
        self.assertEqual(result['summary']['decision'], 'SOURCE_NARROWER')
        self.assertEqual(study.calculate(graph, True, result, lambda: None)['status'], 'AUDIT_PASS')

    def test_age_free_source_has_equal_variance(self):
        s = study.NEUTRAL
        a, w = ('SPACE', 'q', 1), ('q', 'SPACE', 0)
        graph = {s: {('q', False): (F(1, 2), a), ('q', True): (F(1, 2), w)},
                 a: {('q', True): (F(1), w)}, w: {('q', True): (F(1), w)}}
        result = study.calculate(graph, False, None, lambda: None)
        self.assertEqual(result['summary']['decision'], 'EQUAL_VARIANCE')
        self.assertEqual(result['summary']['mean'], '3/2')
        self.assertEqual(result['summary']['source_variance'], '1/4')
        self.assertEqual(study.calculate(graph, True, result, lambda: None)['status'], 'AUDIT_PASS')

    def test_reject_nonabsorbing_pool(self):
        with self.assertRaises(AssertionError):
            study.require_absorption({('q', 'q'): {('q', 'q'): F(1)}})


if __name__ == '__main__':
    unittest.main()
