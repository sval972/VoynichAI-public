from itertools import product
from math import fsum
import unittest

import numpy as np

from tools import E1305 as study


class FreshSpellingTests(unittest.TestCase):
    def test_neighborhood_occurrence_counts_match_exhaustive_oracle(self):
        pool = ((0, 0, 0), (0, 0, 0), (1, 0, 1), (0, 2, 0))
        counts = {}
        for w in product(range(3), repeat=3):
            n = sum(sum(a != b for a, b in zip(w, d)) == 1 for d in pool)
            if w not in pool and n:
                counts[w] = n
        for audit in (False, True):
            self.assertEqual(study.neighborhood(pool, 3, audit), counts)

    def test_common_neighborhood_mass_after_normalization(self):
        rng = np.random.default_rng(1305)
        pool = ((0, 0, 0), (0, 0, 0), (0, 1, 0))
        model = (None, rng.dirichlet([1, 2, 3], size=(4, 4)), {},
                 rng.uniform(.1, .7, size=(4, 4, 3)))
        weights = tuple(study.mass.factors(model, 3, 65))
        context = 1
        fresh = [w for w in product(range(3), repeat=3) if w not in pool]
        direct = {w: np.prod([f[(context, 3, *w)[i:i+3]] for i, f in enumerate(weights)]) for w in fresh}
        total = fsum(direct.values())
        for audit in (False, True):
            choices = study.neighborhood(pool, 3, audit)
            scales = study.prior.length.length_scales(weights, context, audit)
            norm = study.normalizers(pool, choices, context, weights, scales)
            distributions = {m: {} for m in study.MODELS}
            for w, p in direct.items():
                logs = study.score(choices.get(w, 0), len(pool), norm)
                for m in study.MODELS:
                    distributions[m][w] = p/total * 2**logs[m]
            for d in distributions.values():
                self.assertAlmostEqual(fsum(d.values()), 1.)
            inside = [fsum(distributions[m][w] for w in choices) for m in ('support', 'count')]
            self.assertAlmostEqual(*inside)
            self.assertAlmostEqual(inside[0], 2*norm['neighbor']/(1+norm['neighbor']))
            self.assertGreater(inside[0], norm['neighbor'])

    def test_fresh_gate_keeps_non_neighbors_and_removes_exact(self):
        base = dict(locus='locus', group='group', fold=0, length=3)
        donors = [tuple('aaa'), tuple('aaa'), tuple('aao')]
        cases = [(dict(base, word_index=i), tuple(w), 'a', [], donors)
                 for i, w in enumerate(('aaa', 'aoa', 'ooo'))]
        a, b = [study.prepare(dict(excluded=[]), cases, 1, audit, lambda: None)[0] for audit in (False, True)]
        self.assertEqual(a, b)
        self.assertEqual(a['support']['excluded_exact'], 1)
        self.assertEqual(a['support']['neighbor'], 1)
        self.assertEqual(a['support']['nonneighbor'], 1)
        self.assertFalse(a['support']['passes'])


if __name__ == '__main__':
    unittest.main()
