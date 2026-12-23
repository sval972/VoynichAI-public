from collections import Counter
from fractions import Fraction
import unittest

from tests.test_word_transition_class import fixture as source_fixture
from tools import E1258 as study


def fixture():
    rows, result = study.exact.prepare(source_fixture(), False, lambda: None)
    study.exact.evaluate(rows, result, 1255000, False, lambda: None)
    return result


class TestWordClassOrdering(unittest.TestCase):
    def test_fitting_excludes_entire_query_fold(self):
        a = (0, tuple('aoaea'))
        b = (1, tuple('aeaoa'))
        expected = study.fit([a, b], False)
        self.assertEqual(expected, study.fit([a, b], True))
        self.assertEqual(expected[0]['context', 'a', 'e'], Counter({'a': 1}))
        self.assertNotIn(('context', 'o', 'a'), expected[0])
        self.assertNotIn(('context', 'e', 'a'), expected[1])

    def test_exact_normalization_and_context_signal(self):
        forms = [tuple('aoaea'), tuple('aeaoa')]
        rows = {('context', 'a', 'o'): Counter({'a': 20}),
                ('context', 'o', 'a'): Counter({'e': 20}),
                ('context', 'a', 'e'): Counter({'a': 20})}
        a = study.probabilities(forms, rows, False)
        b = study.probabilities(forms, rows, True)
        self.assertEqual(a, b)
        self.assertEqual(a[1], [Fraction(1, 2)]*2)
        self.assertGreater(a[0][0], Fraction(1, 2))

    def test_edge_signal_and_role_priority(self):
        forms = [tuple('aoaea'), tuple('aeaoa')]
        rows = {('edge', 'SECOND'): Counter({'e': 5}), ('edge', 'PENULTIMATE'): Counter({'o': 5})}
        context, edge = study.probabilities(forms, rows, True)
        self.assertEqual(context, [Fraction(1, 2)]*2)
        self.assertEqual(edge, [Fraction(1, 122), Fraction(121, 122)])
        self.assertEqual(study.role(1, 3), 'PENULTIMATE')
        self.assertEqual(study.role(1, 2), 'LAST')

    def test_no_vocabulary_hits_still_scores(self):
        saved = fixture()
        for record in saved['classes']:
            if record['status'] == 'VARIABLE':
                record['off_fold_counts'] = [[0]*len(record['variants']) for _ in range(5)]
        result = study.evaluate(saved, True, lambda: None, 0)
        self.assertEqual(result['unattested']['words'], result['support']['words'])
        self.assertGreater(result['unattested']['means']['context_uniform'], 0)

    def test_support_failure_does_not_fit(self):
        saved = fixture()
        saved['support']['passes'] = False
        result = study.run(False, lambda _: saved, lambda: None)
        self.assertEqual(result['outcome'], 'UNASSESSABLE_WORD_CLASS_ORDERING')
        self.assertTrue(all(not r['summaries'] for r in result['results'].values()))


if __name__ == '__main__':
    unittest.main()
