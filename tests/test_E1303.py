from itertools import product
import unittest

import numpy as np

from tools import E1303 as study


class GenericNeighborTests(unittest.TestCase):
    def test_all_distance_intersections_against_exhaustive_oracle(self):
        donor = (0, 0, 0)
        universe = list(product(range(3), repeat=3))
        candidates = [w for w in universe if len(study.prior.changes(w, donor)) == 2]
        for earlier in universe:
            expected = {w for w in candidates if len(study.prior.changes(w, earlier)) == 1}
            for audit in (False, True):
                self.assertEqual(study.neighbor_union(donor, (earlier,), 3, audit), expected)

    def test_weighted_mass_uses_the_union_and_conditions_on_neighbor(self):
        donor = (0, 0, 0)
        pool = [donor, (1, 0, 0), (2, 2, 2)]
        anchors = study.prior.anchors(donor, pool)
        words = sorted(study.neighbor_union(donor, pool, 3, False))
        self.assertEqual(len(words), 7)
        self.assertEqual(sum(study.is_bridge(w, anchors) for w in words), 4)
        rng = np.random.default_rng(1303)
        model = (None, rng.dirichlet([1, 2, 3], size=(4, 4)), {},
                 rng.uniform(.15, .75, size=(4, 4, 3)))
        weights = tuple(study.mass.factors(model, 3, 65))
        for context in (0, 2):
            raw = {}
            for word in words:
                history = (context, 3, *word)
                raw[word] = np.prod([factor[history[i:i+3]] for i, factor in enumerate(weights)])
            numerator = sum(p for w, p in raw.items() if study.is_bridge(w, anchors))
            expected = numerator/sum(raw.values())
            for audit in (False, True):
                scales = study.prior.length.length_scales(weights, context, audit)
                self.assertAlmostEqual(study.probability(words, anchors, context, weights, scales), expected)

    def test_preserve_unbridged_with_neighbor_and_exclude_without_neighbor(self):
        result = dict(support={}, excluded=[])
        entry = dict(source_index=0, word_index=2, group='g', fold=0, length=3)
        donor = tuple('aaa')
        cases = [(entry, tuple('ooa'), 'a', [], [donor, tuple('ooo')]),
                 (dict(entry, source_index=1), tuple('ooa'), 'a', [], [donor])]
        old, pairs = study.prior.prepare(result, cases, dict(targets=2, groups=1), lambda: None)
        qualified, _ = study.prepare(old, pairs, cases, False, lambda: None)
        self.assertEqual(qualified['support']['original_pairs'], 2)
        self.assertEqual(qualified['support']['pairs'], 1)
        self.assertEqual(qualified['support']['no_neighbor'], 1)
        self.assertFalse(qualified['eligible'][0]['bridge'])


if __name__ == '__main__':
    unittest.main()
