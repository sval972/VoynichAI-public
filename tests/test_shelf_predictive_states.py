from fractions import Fraction as F
import unittest

from tools import E1185 as study


class PredictiveStateTests(unittest.TestCase):
    def test_delayed_difference_and_duplicate_state(self):
        graph = {'a': {('q', True): (F(1), 'a')}, 'b': {('o', True): (F(1), 'b')},
                 'u': {('d', False): (F(1), 'a')}, 'v': {('d', False): (F(1), 'b')},
                 'w': {('d', False): (F(1), 'a')}}
        partitions = study.refine(graph)
        distances = study.pair_distances(graph)
        self.assertEqual(distances['u', 'v'], 2)
        self.assertNotIn(('u', 'w'), distances)
        self.assertEqual(partitions[-1]['u'], partitions[-1]['w'])
        suffix = study.distinguishing_word(graph, partitions, ('u', 'v'), 2)
        self.assertEqual(suffix, [['d', False], ['o', True]])
        self.assertEqual(study.path(graph, 'u', suffix)[0], 0)
        self.assertEqual(study.audit_word_masses(graph, suffix)['v'], 1)

    def test_neutral_counterexample_and_complete_pair_audit(self):
        s = study.NEUTRAL
        a, b, c, w = (study.SPACE, 'q', 1), ('q', 'q', 2), ('q', 'q', 3), ('q', study.SPACE, 0)
        graph = {s: {('q', False): (F(1), a)}, a: {('q', False): (F(1), b)},
                 b: {('q', True): (F(1, 2), w), ('q', False): (F(1, 2), c)},
                 c: {('q', True): (F(1), w)}, w: {('q', False): (F(1), a)}}
        result = study.calculate(graph, {s}, False, None, lambda: None)
        self.assertTrue(result['summary']['age_observable_after_neutral'])
        self.assertEqual(result['witness']['probabilities'], ['1/2', '0'])
        self.assertEqual(list(map(len, result['witness']['prefixes'])), [2, 3])
        audited = study.calculate(graph, {s}, True, result, lambda: None)
        self.assertEqual(audited['audited_unordered_pairs'], 10)

    def test_normalization_rejects_invalid_model(self):
        record = dict(status='COMPLETE', reachable_state_count=289,
                      kernel=[dict(state=list(study.NEUTRAL), outcomes=[['q', False, '1/2']])])
        with self.assertRaises(AssertionError):
            study.parse_model(record)


if __name__ == '__main__':
    unittest.main()
