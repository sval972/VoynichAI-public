from collections import Counter
from fractions import Fraction
import unittest

from tests.test_word_transition_class import fixture as source_fixture
from tools import E1260 as study


def fixture():
    frame = source_fixture()
    for row in frame:
        opening, middle, final = row['line'].split(' ')
        row['line'] = f'{opening} s{middle}t {final}'
    _, archive = study.ordering.exact.prepare(frame, False, lambda: None)
    return archive


class TestWordInteriorClocks(unittest.TestCase):
    def test_reflected_window_and_edge_anchors(self):
        for n in range(1, 18):
            word = tuple('aeoidklyrnmsptqfg'[:n])
            a, b = (study.clocks(word, mode) for mode in (False, True))
            self.assertEqual(a, b)
            self.assertEqual({start for _, start, _, _, _ in a}, {end for _, _, end, _, _ in a})
            self.assertTrue(all(2 <= i < len(word)-2 for i, *_ in a))

    def test_fit_excludes_physical_fold(self):
        words = [(0, tuple('saoaeat')), (1, tuple('saeaoat'))]
        a, b = (study.fit(words, mode) for mode in (False, True))
        self.assertEqual(a, b)
        self.assertEqual(a[0][1]['end', 5, ('s', 'a')], Counter({'e': 1}))
        self.assertEqual(a[1][1]['end', 5, ('s', 'a')], Counter({'o': 1}))

    def test_normalized_predictions_and_shared_center(self):
        candidates = [tuple('saoaeat'), tuple('saeaoat')]
        positions = {('end', 5, ('s', 'a')): Counter({'o': 24}),
                     ('start', 4, ('a', 'o')): Counter({'e': 24})}
        p, s, e = study.normalize(candidates, ({}, positions), True)
        self.assertEqual(p, [Fraction(1, 2)]*2)
        self.assertEqual(s, p)
        self.assertGreater(e[0], Fraction(1, 2))
        self.assertEqual(study.normalize(candidates, ({}, positions), False), [p, s, e])

    def test_pooled_is_exactly_the_prior_context_model(self):
        words = [(0, tuple('saoaeat')), (1, tuple('saeaoat'))]
        candidates = [w for _, w in words]
        model = study.fit(words, False)[2]
        actual = study.normalize(candidates, model, False)[0]
        self.assertEqual(actual, study.ordering.probabilities(candidates, model[0], False)[0])

    def test_fixed_edge_singletons_are_not_scored(self):
        _, archive = study.ordering.exact.prepare(source_fixture(), False, lambda: None)
        _, cases, result = study.prepare(archive, lambda: None)
        self.assertFalse(cases)
        self.assertEqual(result['support']['original_variable'], 48)
        self.assertTrue(all(row['disposition'] == 'FIXED_EDGE_SINGLETON' for row in result['ledger']))
        self.assertEqual(study.run(False, lambda _: archive, lambda: None)['outcome'],
                         'UNASSESSABLE_INTERIOR_CLOCK_SUPPORT')


if __name__ == '__main__':
    unittest.main()
