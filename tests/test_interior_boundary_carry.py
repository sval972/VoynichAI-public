from collections import Counter
from fractions import Fraction
import unittest

from tests.test_word_transition_class import fixture as source_fixture
from tools import E1248 as context
from tools import E1262 as study


def fixture():
    frame = source_fixture()
    for i, row in enumerate(frame):
        _, middle, final = row['line'].split(' ')
        left = 'o oy' if i % 2 == 0 else 'oy o'
        row['line'] = f'{left} s{middle}t {final}'
    occurrences = context.prepare(frame, False, lambda: None)
    _, classes = study.ordering.exact.prepare(frame, False, lambda: None)
    return {(s, v): data for s, data in zip(study.STUDIES, (occurrences, classes)) for v in study.base.VIEWS}


class TestInteriorBoundaryCarry(unittest.TestCase):
    def test_opening_and_previous_are_distinct_and_same_line_only(self):
        inputs = fixture()
        contexts = study.context_index(inputs['E1248', 'ZL_EVA'])
        self.assertEqual([v[1:3] for k, v in contexts.items() if k[:2] == (0, 1)], [(False, False)])
        self.assertEqual([v[1:3] for k, v in contexts.items() if k[:2] == (0, 2)], [(True, False)])
        self.assertEqual([v[1:3] for k, v in contexts.items() if k[:2] == (1, 2)], [(False, True)])

    def test_foreign_spelling_refuses(self):
        inputs = fixture()
        archived = inputs['E1255', 'ZL_EVA']
        archived['classes'][0]['occurrences'][0]['word'] = ['i']
        with self.assertRaises(AssertionError):
            study.prepare(inputs['E1248', 'ZL_EVA'], archived, lambda: None)

    def test_fit_isolation_and_equal_row_events(self):
        words = [(0, tuple('saoaeat'), True, False), (1, tuple('saeaoat'), False, True)]
        a, b = (study.fit(words, audit) for audit in (False, True))
        self.assertEqual(a, b)
        self.assertEqual(a[0][1]['near', False, 's', 'a'], Counter({'e': 1}))
        self.assertEqual(a[0][1]['open', True, 's', 'a'], Counter({'e': 1}))
        self.assertNotIn(('near', True, 's', 'a'), a[0][1])

    def test_normalized_carry_effect_and_given_edges(self):
        candidates = [tuple('saoaeakat'), tuple('saeaoakat')]
        table = {('near', True, 's', 'a'): Counter({'o': 24}),
                 ('open', True, 'k', 'a'): Counter({'t': 24})}
        a = study.probabilities(candidates, ({}, table), True, True, False)
        b = study.probabilities(candidates, ({}, table), True, True, True)
        self.assertEqual(a, b)
        self.assertGreater(a[0][0], Fraction(1, 2))
        self.assertEqual(a[1], a[2])
        for word in candidates:
            _, opening, reset = study.weights(word, ({}, table), True, True, False)
            self.assertEqual(opening, reset)

    def test_support_stop_receipt_is_serializable(self):
        empty = dict(outcome='UNASSESSABLE_BOUNDARY_CARRY_SUPPORT',
                     summaries={}, results={v: dict(support=dict(passes=False)) for v in study.base.VIEWS})
        receipt = study.receipt(empty, False, {}, [], 0.)
        self.assertEqual(receipt['discordant_near_open'], {v: None for v in study.base.VIEWS})


if __name__ == '__main__':
    unittest.main()
