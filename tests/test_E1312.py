import unittest
from collections import Counter
from itertools import product
from math import prod

import numpy as np

from tools import E1312 as study


class ExchangeTests(unittest.TestCase):
    def test_exchange_and_replacement_with_repeated_symbols(self):
        donor = (0, 1, 1)
        for audit in (False, True):
            self.assertEqual(study.exchanges(donor, audit), [(1, 0, 1), (1, 1, 0)])
            self.assertTrue(study.is_swap(donor, (1, 1, 0), audit))
            self.assertFalse(study.is_swap(donor, (2, 0, 1), audit))
            self.assertEqual(study.exchanges((1, 1, 1), audit), [])

    def test_sparse_probability_against_full_nonuniform_shell(self):
        donor = (0, 1, 1)
        weights = [np.arange(1+i, 49+i).reshape(4, 4, 3) for i in range(3)]
        context = 1
        all_mass, swap_mass = 0, 0
        for word in product(range(3), repeat=3):
            if sum(x != y for x, y in zip(word, donor)) == 2:
                history = (context, 3, *word)
                probability = prod(int(w[history[i:i+3]]) for i, w in enumerate(weights))
                all_mass += probability
                if Counter(word) == Counter(donor):
                    swap_mass += probability
        for audit in (False, True):
            scales = study.length.length_scales(weights, context, audit)
            p = study.probability(donor, context, weights, scales, 2, audit)
            self.assertAlmostEqual(p, swap_mass/all_mass)
            self.assertEqual(study.probability((1, 1, 1), context, weights, scales, 0, audit), 0)

    def test_deterministic_replacements_are_retained(self):
        cases = [(dict(shell=12, target=[1, 0, 1], group='f1'), (0, 0, (0, 1, 1), None)),
                 (dict(shell=12, target=[0, 0, 1], group='f1'), (0, 0, (1, 1, 1), None))]
        for audit in (False, True):
            result, pairs = study.prepare(dict(support={}, excluded=[]), cases, audit, lambda: None)
            self.assertEqual(len(pairs), 2)
            self.assertEqual(result['support']['mutable_swaps'], 1)
            self.assertEqual(result['support']['deterministic_replacements'], 1)
            self.assertFalse(result['support']['passes'])

    def test_joint_rule_needs_both_comparators(self):
        def row(mean):
            return dict(mean=mean, low=mean-.005, high=mean+.005)

        gains = dict(swap_replace=row(.04), swap_base=row(.02), replace_base=row(-.02))
        self.assertEqual(study.decide(dict(ZL=gains, IT=gains)), 'SWAP_EXCHANGE_ADVANTAGE')
        self.assertEqual(study.decide(dict(ZL=gains, IT=dict(gains, swap_base=row(.01)))), 'UNRESOLVED')


if __name__ == '__main__':
    unittest.main()
