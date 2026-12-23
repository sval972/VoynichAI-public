import itertools
import math
import unittest

from tools import E1210 as study


class LatentLineWordTests(unittest.TestCase):
    # A fixed normalized prior and a different normalized BASE law after each word.
    prior = {'a': .5, 'b': .3, 'c': .2}
    transitions = {
        'a': {'a': .6, 'b': .1, 'c': .3},
        'b': {'a': .1, 'b': .8, 'c': .1},
        'c': {'a': .3, 'b': .2, 'c': .5},
    }

    def score(self, words, rate=study.RATE):
        baseline = [self.prior[words[0]], *(self.transitions[a][b] for a, b in zip(words, words[1:]))]
        logs = [math.log2(p) for p in baseline]
        prior = {word: math.log2(self.prior[word]) for word in words}
        producer, mass = study.score_words(words, logs, prior, rate, False)
        auditor, audit_mass = study.score_words(words, logs, prior, rate, True)
        self.assertAlmostEqual(mass, audit_mass)
        for key in producer:
            self.assertAlmostEqual(producer[key], auditor[key], places=12)
        return {key: 2**value for key, value in producer.items()}, mass

    def test_exact_enumeration_and_total_mass_with_dynamic_context(self):
        totals = dict(base=0, redraw=0, shared=0)
        rate = float(study.RATE)
        for words in itertools.product(self.prior, repeat=4):
            baseline = [self.prior[words[0]], *(self.transitions[a][b] for a, b in zip(words, words[1:]))]
            expected_shared = math.fsum(
                prior * math.prod((1 - rate) * p + rate * (word == anchor)
                                  for word, p in zip(words, baseline))
                for anchor, prior in self.prior.items()
            )
            expected_redraw = math.prod((1 - rate) * p + rate * self.prior[word]
                                        for word, p in zip(words, baseline))
            scores, _ = self.score(words)
            self.assertAlmostEqual(scores['shared'], expected_shared, places=14)
            self.assertAlmostEqual(scores['redraw'], expected_redraw, places=14)
            self.assertAlmostEqual(scores['base'], math.prod(baseline), places=14)
            for key in totals:
                totals[key] += scores[key]
        for value in totals.values():
            self.assertAlmostEqual(value, 1, places=14)

    def test_first_prediction_matches_all_rivals_when_prior_is_initial_base(self):
        for word, probability in self.prior.items():
            scores, _ = self.score((word,))
            for value in scores.values():
                self.assertAlmostEqual(value, probability, places=14)

    def test_zero_weight(self):
        scores, _ = self.score(('a', 'b', 'b'), rate=0)
        self.assertEqual(scores['shared'], scores['base'])
        self.assertEqual(scores['redraw'], scores['base'])

    def test_full_and_partial_support_of_observed_partition(self):
        _, partial = self.score(('a', 'b', 'b'))
        _, full = self.score(('a', 'b', 'c'))
        self.assertAlmostEqual(partial, .8)
        self.assertAlmostEqual(full, 1)

    def test_tiny_probability_copy_paths_do_not_underflow(self):
        words = ('rare',) * 4
        logs = [-1100, -1300, -1500, -1700]
        prior = {'rare': -1100}
        expected = -1100 + len(words) * math.log2(study.RATE)
        for audit in (False, True):
            scores, _ = study.score_words(words, logs, prior, study.RATE, audit)
            self.assertAlmostEqual(scores['shared'], expected, places=10)
            self.assertTrue(all(math.isfinite(value) for value in scores.values()))
