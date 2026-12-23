from fractions import Fraction
from itertools import product
import unittest

from tests.test_q_context_change import fixture as source_fixture
from tools import E1252 as previous
from tools import E1253 as study


def fixture():
    original = {view: source_fixture(copy=i == 0) for i, view in enumerate(study.base.VIEWS)}
    saved = {view: previous.prepare(value, False, lambda: None) for view, value in original.items()}
    previous.analyze(saved, lambda: None)
    return {(trial, view): group[view] for trial, group in zip(study.STUDIES, (original, saved))
            for view in study.base.VIEWS}


def toy_key(identity, shape=(('a',),)):
    return ('f20r', 'f20', ((f'L{identity}', 1), (f'R{identity}', 1)), (shape, shape),
            ('a',), 'SECOND', False, True)


def source(links, loci=None):
    totals = (sum(o for o, _, active in links.values() if active),
              sum((e for _, e, active in links.values() if active), Fraction()))
    return links, (loci or {}), totals


class TestWitnessAccounting(unittest.TestCase):
    def test_expectations_agree_for_all_small_margins(self):
        for sizes in product(range(1, 6), repeat=2):
            for counts in product(*(range(n+1) for n in sizes)):
                self.assertEqual(study.expectation(sizes, counts, False), study.expectation(sizes, counts, True))

    def test_exact_signed_terms(self):
        k = list(map(toy_key, range(6)))
        half, quarter = Fraction(1, 2), Fraction(1, 4)
        zl = source({k[0]: (0, quarter, True), k[1]: (1, half, False), k[2]: (1, half, True),
                     k[3]: (1, half, False), k[4]: (1, half, True)})
        it = source({k[0]: (1, half, True), k[1]: (1, quarter, True), k[2]: (0, half, False),
                     k[3]: (0, half, False), k[5]: (1, half, True)})
        result = study.account(zl, it, lambda: None)['summary']
        self.assertEqual(result['kinds']['SHARED_NEITHER_SCORED'], 1)
        self.assertEqual([v['exact'] for v in result['terms'].values()], ['1', '-1/4', '3/4', '-1/2', '1/2', '-1/2'])
        self.assertEqual(result['delta']['exact'], '1')
        self.assertEqual(result['remainder'], '0')

    def test_different_tail_cannot_join(self):
        k, other = toy_key(0), toy_key(0, (('b',),))
        loci = {('f20r', label): ('f20', other[3][0]) for label in ('L0', 'R0')}
        zl = source({k: (1, Fraction(1, 2), True)})
        it = source({other: (1, Fraction(1, 2), True)}, loci)
        result = study.account(zl, it, lambda: None)['summary']
        self.assertEqual(result['kinds'], {'UNMATCHED_IT': 1, 'UNMATCHED_ZL': 1})
        self.assertEqual(result['unmatched_reasons']['ZL'], {'DIFFERENT_TAIL_OR_GROUP': 1})
        self.assertEqual(result['unmatched_reasons']['IT'], {'MISSING_ADMITTED_LOCUS': 1})

    def test_wrong_source_slot_refuses(self):
        inputs = fixture()
        view = 'ZL_EVA'
        saved = inputs['E1252', view]
        saved['pages'][0]['cells'][0]['slots'][0][2] = 'different'
        with self.assertRaises(AssertionError):
            study.projection(inputs['E1248', view], saved, False, lambda: None)


if __name__ == '__main__':
    unittest.main()
