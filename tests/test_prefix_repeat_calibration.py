import itertools
import math
import unittest

from tools import E1211 as study


class PrefixRepeatTests(unittest.TestCase):
    prior = {'a': .5, 'b': .3, 'c': .2}
    transitions = {
        's': prior,
        'a': {'a': .6, 'b': .1, 'c': .3},
        'b': {'a': .1, 'b': .8, 'c': .1},
        'c': {'a': .3, 'b': .2, 'c': .5},
    }

    def log_word(self, word, context):
        return math.log2(self.transitions[context][word])

    def test_enumeration_with_unseen_anchor_and_repeated_prefix(self):
        rate = float(study.RATE)
        for words in itertools.product(self.prior, repeat=4):
            producer = list(study.forecasts(words, 's', self.log_word, study.RATE, False))
            auditor = list(study.forecasts(words, 's', self.log_word, study.RATE, True))
            for i, (p, a) in enumerate(zip(producer, auditor, strict=True), 2):
                prefix = words[:i]
                anchor_weights = {
                    anchor: prior * math.prod((1 - rate) * self.transitions[context][word] + rate * (anchor == word)
                                              for context, word in zip(('s', *prefix[:-1]), prefix, strict=True))
                    for anchor, prior in self.prior.items()
                }
                denominator = sum(anchor_weights.values())
                for lag, distance in study.LAGS:
                    donor = words[i - distance]
                    baseline = self.transitions[words[i - 1]][donor]
                    expected = dict(base=baseline, redraw=(1 - rate) * baseline + rate * self.prior[donor],
                                    shared=(1 - rate) * baseline + rate * anchor_weights[donor] / denominator)
                    for key in expected:
                        self.assertAlmostEqual(p[lag]['probabilities'][key], expected[key], places=13)
                        self.assertAlmostEqual(a[lag]['probabilities'][key], expected[key], places=13)
                    self.assertEqual(p[lag]['observed'], int(words[i] == donor))
                    self.assertEqual(p[lag]['observed'], a[lag]['observed'])

    def test_forecast_ignores_current_and_future_actuals(self):
        for audit in (False, True):
            a = next(study.forecasts('abca', 's', self.log_word, study.RATE, audit))
            b = next(study.forecasts('abac', 's', self.log_word, study.RATE, audit))
            for lag, _ in study.LAGS:
                self.assertEqual(a[lag]['probabilities'], b[lag]['probabilities'])
            self.assertNotEqual(a['far']['observed'], b['far']['observed'])

    def test_equal_donors_are_retained_and_zero_rate_reduces_to_base(self):
        for audit in (False, True):
            row = next(study.forecasts('aaa', 's', self.log_word, 0, audit))
            self.assertEqual(row['near'], row['far'])
            self.assertEqual(row['near']['observed'], 1)
            for p in row['near']['probabilities'].values():
                self.assertAlmostEqual(p, .6, places=13)

    def test_two_word_lines_produce_no_opportunities(self):
        for audit in (False, True):
            self.assertEqual(list(study.forecasts('ab', 's', self.log_word, study.RATE, audit)), [])

    def test_conjunction_uses_every_witness_and_lag(self):
        deficit = dict(mean=.015, low=.002, high=.030)
        equivalent = dict(mean=.001, low=-.005, high=.006)
        summary = {view: {lag: dict(base=deficit, redraw=deficit, shared=equivalent)
                          for lag, _ in study.LAGS} for view in study.base.VIEWS}
        self.assertEqual(study.decide(summary), 'REPAIR')
        summary[study.base.VIEWS[0]]['near']['shared'] = deficit
        self.assertEqual(study.decide(summary), 'UNRESOLVED')
        for view in summary.values():
            for row in view.values():
                row['shared'] = deficit
        self.assertEqual(study.decide(summary), 'PERSISTENT_DEFICIT')
