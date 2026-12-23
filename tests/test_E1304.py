from itertools import product
import unittest

import numpy as np

from tools import E1304 as study


class FullShellNeighborTests(unittest.TestCase):
    def test_joint_masses_and_bridge_replay(self):
        donor = (0, 0, 0)
        pool = (donor, (1, 0, 0), (2, 2, 2))
        anchors = study.prior.anchors(donor, pool)
        universe = list(product(range(3), repeat=3))
        shell = [w for w in universe if len(study.prior.changes(donor, w)) == 2]
        rng = np.random.default_rng(1304)
        model = (None, rng.dirichlet([1, 3, 2], size=(4, 4)), {},
                 rng.uniform(.15, .65, size=(4, 4, 3)))
        weights = tuple(study.mass.factors(model, 3, 65))
        raw = {}
        for w in shell:
            path = (2, 3, *w)
            raw[w] = np.prod([factor[path[i:i+3]] for i, factor in enumerate(weights)])
        for audit in (False, True):
            scales = study.prior.length.length_scales(weights, 2, audit)
            words = sorted(study.neighbors.neighbor_union(donor, pool, 3, audit))
            result = study.probability(words, anchors, donor, 2, weights, scales, audit)
            self.assertAlmostEqual(result['neighbor'], sum(raw[w] for w in words)/sum(raw.values()))
            expected_bridge = study.prior.bridge_probability(donor, anchors, 2, weights, scales, audit)
            self.assertAlmostEqual(result['bridge'], expected_bridge)
            self.assertGreater(result['neighbor'], result['bridge'])

    def test_full_support_includes_absent_neighbor(self):
        entry = dict(source_index=0, word_index=1, group='g', fold=0, length=3)
        cases = [(entry, tuple('ooa'), 'a', [], [tuple('aaa'), tuple('ooo')]),
                 (dict(entry, source_index=1), tuple('ooa'), 'a', [], [tuple('aaa')])]
        old, pairs = study.prior.prepare(dict(support={}, excluded=[]), cases,
                                         dict(targets=2, groups=1), lambda: None)
        for audit in (False, True):
            result, _ = study.prepare(old, pairs, cases, audit, lambda: None)
            self.assertEqual(result['support']['pairs'], 2)
            self.assertEqual(result['support']['no_neighbor'], 1)
            self.assertEqual(result['support']['generic_only'], 1)
            self.assertEqual([r['neighbor'] for r in result['eligible']], [True, False])

    def test_winner_and_empty_neighborhood(self):
        self.assertEqual(study.probability([], (), (), 0, None, None, False), dict(neighbor=0., bridge=0.))
        self.assertEqual(study.score(dict(neighbor=False, bridge=False), dict(neighbor=0., bridge=0.)),
                         dict(neighbor=0., bridge=0., base=0.))
        pos = dict(mean=.03, low=.01, high=.05)
        view = dict(neighbor_bridge=pos, neighbor_base=pos, bridge_base=pos)
        self.assertEqual(study.decide(dict(ZL=view, IT=view)), 'NEIGHBOR_FULL_SHELL_ADVANTAGE')
        self.assertEqual(study.decide({}), 'UNASSESSABLE_NEIGHBOR_COMPARISON_SUPPORT')


if __name__ == '__main__':
    unittest.main()
