from fractions import Fraction
import unittest

from tests.test_word_transition_class import fixture as source_fixture
from tools import E1259 as study


def fixture():
    frame = source_fixture()
    for row in frame[:4]:
        row['line'] = 'o saoaeat o'
    exact = study.ordering.exact
    words, archive = exact.prepare(frame, False, lambda: None)
    exact.evaluate(words, archive, 1255000, False, lambda: None)
    ordered = study.ordering.run(False, lambda _: archive, lambda: None)
    ordered['outcome'] = 'UNRESOLVED'
    return {('E1258', None): ordered} | {('E1255', v): archive for v in study.base.VIEWS}


class TestWordEdgeAccounting(unittest.TestCase):
    def test_singletons_have_exactly_zero_interior_gain(self):
        words = [tuple('aoaea'), tuple('aeaoa')]
        p = [Fraction(3, 4), Fraction(1, 4)]
        q = [Fraction(1, 2)]*2
        result, bins = study.factors(words, p, q, False)
        self.assertEqual(bins, 2)
        self.assertEqual(result[0], (Fraction(3, 2), 1, Fraction(3, 2), 1))
        self.assertEqual(study.factors(words, p, q, True), (result, bins))

    def test_fixed_edge_pair_exposes_interior(self):
        words = [tuple('saoaeat'), tuple('saeaoat')]
        p = [Fraction(3, 4), Fraction(1, 4)]
        q = [Fraction(1, 2)]*2
        result, bins = study.factors(words, p, q, True)
        self.assertEqual(bins, 1)
        self.assertEqual(result[0], (1, Fraction(3, 2), Fraction(3, 2), 2))
        self.assertEqual(result[1], (1, Fraction(1, 2), Fraction(1, 2), 2))

    def test_nonuniform_position_or_nonunit_vectors_refused(self):
        words = [tuple('saoaeat'), tuple('saeaoat')]
        p = [Fraction(3, 4), Fraction(1, 4)]
        with self.assertRaises(AssertionError):
            study.factors(words, p, p, True)
        with self.assertRaises(AssertionError):
            study.factors(words, p, [Fraction(1, 2)]*3, False)

    def test_wrong_candidate_refused(self):
        inputs = fixture()
        saved = inputs['E1258', None]['results']['ZL_EVA']
        row = saved['classes'][0]['occurrences'][0]
        row['candidate'] = 1-row['candidate']
        with self.assertRaises(AssertionError):
            study.run(True, lambda s, v: inputs[s, v], lambda: None)


if __name__ == '__main__':
    unittest.main()
