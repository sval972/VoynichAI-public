from itertools import product
import unittest

import numpy as np

from tools import E1300 as study


class IntermediateTests(unittest.TestCase):
    def test_union_and_exact_conditional_mass(self):
        donor = (0, 0, 1)
        pool = {donor, (1, 0, 1), (0, 2, 1), (2, 2, 2)}
        universe = list(product(range(3), repeat=len(donor)))
        two = [w for w in universe if len(study.changes(donor, w)) == 2]
        bridged = [w for w in two if any(len(study.changes(donor, m)) == len(study.changes(m, w)) == 1
                                         for m in pool)]
        available = study.anchors(donor, pool)
        self.assertIn((1, 2, 1), bridged)
        self.assertEqual(len(bridged), study.candidate_count(available, 3))
        rng = np.random.default_rng(1300)
        model = (None, rng.dirichlet([1, 3, 2], size=(4, 4)), {},
                 rng.uniform(.15, .65, size=(4, 4, 3)))
        weights = tuple(study.mass.factors(model, 3, 5))

        def probability(w, context):
            history = (context, 3, *w)
            return np.prod([factor[history[i:i+3]] for i, factor in enumerate(weights)])

        for audit in (False, True):
            self.assertEqual(study.bridge_candidates(donor, available, 3, audit), bridged)
            for context in (0, 2):
                expected = sum(probability(w, context) for w in bridged)/sum(probability(w, context) for w in two)
                scales = study.length.length_scales(weights, context, audit)
                actual = study.bridge_probability(donor, available, context, weights, scales, audit)
                self.assertAlmostEqual(expected, actual)

    def test_deterministic_and_normalized_models(self):
        donor = (0, 0, 0)
        self.assertEqual(study.bridge_candidates(donor, ((), (), ()), 3, False), [])
        all_choices = ((1, 2),)*3
        self.assertEqual(study.candidate_count(all_choices, 3), 12)
        self.assertEqual(len(study.bridge_candidates(donor, all_choices, 3, True)), 12)
        self.assertEqual(study.scores(False, 0), dict.fromkeys(study.MODELS, 0.))
        self.assertEqual(study.scores(True, 1), dict.fromkeys(study.MODELS, 0.))
        for model in study.MODELS:
            p = .3
            normalizer = p*2**study.scores(True, p)[model]+(1-p)*2**study.scores(False, p)[model]
            self.assertAlmostEqual(normalizer, 1.)

    def test_support_counts_distinct_donors(self):
        entry = dict(group='g', fold=0, length=3)
        words = [tuple(w) for w in ('aaa', 'aaa', 'oaa')]
        cases = [(entry, tuple('ooa'), 'a', [], words)]
        result = dict(support={}, excluded=[])
        actual, pairs = study.prepare(result, cases, dict(targets=1, groups=1), lambda: None)
        self.assertEqual(actual['support']['pairs'], 1)
        self.assertEqual(actual['support']['mutable_bridged'], 1)
        self.assertTrue(pairs[0][0]['bridge'])
        self.assertFalse(actual['support']['passes'])

    def test_joint_winner_must_beat_both(self):
        pos = dict(mean=.03, low=.01, high=.05)
        mixed = dict(mean=.03, low=-.01, high=.05)
        view = dict(bridge_unbridged=pos, bridge_base=pos, unbridged_base=mixed)
        self.assertEqual(study.decide(dict(ZL=view, IT=view)), 'BRIDGE_INTERMEDIATE_ADVANTAGE')
        self.assertEqual(study.decide(dict(ZL=view, IT=dict(view, bridge_base=mixed))), 'UNRESOLVED')
        self.assertEqual(study.decide({}), 'UNASSESSABLE_INTERMEDIATE_SUPPORT')


if __name__ == '__main__':
    unittest.main()
