import itertools
import unittest
from fractions import Fraction

import numpy as np

from tests.test_directional_age import projected
from tools import E1236 as study


class CutMaskRecoveryTests(unittest.TestCase):
    def test_sum_over_masks_recovers_unrestricted_likelihood(self):
        words = [['sh', 'a'], ['o'], ['cth', 'q'], ['f']]
        line = projected(words)
        g = len(study.control.base.UNITS)
        rng = np.random.default_rng(1236)
        full = rng.uniform(.1, 1., (g+1, g+1, g))
        full /= full.sum(axis=2, keepdims=True)
        full[-1, -1] = 0.
        hazard = rng.uniform(.1, .9, full.shape)
        ages = {a: full[:-1, :-1] for a in study.control.opened.spaces.position.AGES}
        model = full, full, ages, hazard
        length = len(line['glyphs'])
        for audit in (False, True):
            unrestricted, recorded = study.unrestricted_and_fixed(line, model, audit)
            for count in range(3, length+1):
                terms = []
                for cuts in itertools.combinations(range(1, length), count-1):
                    bounds = (0, *cuts, length)
                    lengths = [b-a for a, b in zip(bounds, bounds[1:])]
                    terms.append(study.fixed_mask_log(line['glyphs'], lengths, full, hazard,
                                                      study.control.base.AGE_CAP, audit))
                self.assertAlmostEqual(np.logaddexp.reduce(terms), unrestricted[count-3], places=12)
            self.assertLess(recorded, unrestricted[1])

    def test_joint_posterior_decomposition_matches_direct_small_enumeration(self):
        records = [
            dict(count=2, spectra=np.log([[.2, .3]]*4), fixed=np.log([.1]*4)),
            dict(count=3, spectra=np.log([[.4, .5]]*4), fixed=np.log([.3]*4)),
        ]
        mu = Fraction(1)
        for audit in (False, True):
            answer = study.posterior_components(records, mu, audit, lambda: None)
            total = 0.
            for counts in itertools.product((2, 3), repeat=2):
                prior = 2**study.control.count_model.true_count_prior(counts, mu)
                total += prior * np.prod([np.exp(row['spectra'][0, k-2]) for row, k in zip(records, counts, strict=True)])
            expected = np.log2(.1*.3/total) + study.control.count_model.true_count_prior([2, 3], mu)
            np.testing.assert_allclose(answer['mask'], [expected]*4, rtol=0, atol=1e-12)
            np.testing.assert_allclose(answer['placement'], [np.log2(.1*.3/(.2*.5))]*4, rtol=0, atol=1e-12)
