from fractions import Fraction
import math
import unittest

from tools import E1207 as study


class ImmediateDuplicateTests(unittest.TestCase):
    def test_normalized_routes_for_a_complete_word_distribution(self):
        probabilities = [.25, .5, .25]
        for audit in (False, True):
            p = [2**study.mixture(math.log2(p), i == 2, Fraction(1, 8), audit)
                 for i, p in enumerate(probabilities)]
            self.assertAlmostEqual(sum(p), 1)
            self.assertAlmostEqual(p[2], .25 * 7/8 + 1/8)
            self.assertAlmostEqual(p[1], .5 * 7/8)

    def test_zero_copy_and_small_probability_are_stable(self):
        for audit in (False, True):
            self.assertEqual(study.mixture(-10., True, Fraction(0), audit), -10.)
            self.assertAlmostEqual(study.mixture(-2000., True, study.RATE, audit), -7.)

    def test_donor_order_and_no_first_two_copy_opportunities(self):
        words = [('a',), ('i',), ('a',), ('a',)]
        logs = [-3., -4., -5., -6.]
        scores, diagnostics = study.score_words(words, logs, False)
        self.assertEqual(scores['base'], sum(logs))
        self.assertEqual(diagnostics['near']['matches'], 1)
        self.assertEqual(diagnostics['far']['matches'], 1)
        self.assertGreater(scores['near'], scores['far'])
        study.base.near(list(study.score_words(words, logs, False)), list(study.score_words(words, logs, True)))
        self.assertEqual(study.score_words(words[:2], logs[:2], True)[0], dict(base=-7., near=-7., far=-7.))

    def test_independent_word_cut(self):
        events = list(study.base.events([['q'], ['a', 'i'], ['o'], ['d', 'y', 'o']]))
        self.assertEqual(study.cut(events, False), study.cut(events, True))
        self.assertEqual(study.cut(events, True), ([('a', 'i'), ('o',), ('d', 'y', 'o')], [0, 2, 3, 6]))
