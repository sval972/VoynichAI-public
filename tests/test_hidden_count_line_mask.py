import itertools
import math
import unittest
from fractions import Fraction

import numpy as np

from tools import E1226 as study


class HiddenCountLineMaskTests(unittest.TestCase):
    def test_every_count_marginal_matches_exhaustive_gamma_integration(self):
        likelihoods = [[.2, .4, 0], [0, .3, .5], [.7, .1]]
        mu, lines = Fraction(3, 2), len(likelihoods)
        beta = float(2/mu)
        marginal = [np.zeros(len(row)) for row in likelihoods]
        z = 0
        for vector in itertools.product(*(range(len(row)) for row in likelihoods)):
            n = sum(vector)
            mass = math.factorial(n+1)*beta**2/(beta+lines)**(n+2)
            mass *= math.prod(likelihoods[i][count]/math.factorial(count) for i, count in enumerate(vector))
            for i, count in enumerate(vector):
                marginal[i][count] += mass
            z += mass
        spectra = [[math.log(p) if p else -math.inf for p in row] for row in likelihoods]
        for audit in (False, True):
            actual_z, result = study.outside_posteriors(spectra, mu, audit)
            self.assertAlmostEqual(math.exp(actual_z), z, places=14)
            for i, row in enumerate(result):
                np.testing.assert_allclose(np.exp(row), marginal[i]/z, atol=1e-14, rtol=0)

    def test_single_forced_count(self):
        for audit in (False, True):
            z, rows = study.outside_posteriors([[-math.inf, -2, -math.inf]], Fraction(1), audit)
            self.assertTrue(math.isfinite(z))
            np.testing.assert_array_equal(rows[0], [-math.inf, 0, -math.inf])

    def test_model_axis_units_and_line_mask_decomposition(self):
        mu = Fraction(2)
        visible = dict(source_index=1, group='f1', locus='f1r.1', glyphs=2, words=2, event_sha256='fixture',
                       hidden=[-1., -2., -3.], visible=[-1.4, -2.7, -3.3], mask=[-.4, -.7, -.3])
        coef = [[value*study.LOG2] for value in visible['hidden']]
        hidden = dict(source_index=1, group='f1', locus='f1r.1', glyphs=2, event_sha256='fixture',
                      original_count_audit_only=2, log_coefficients_by_count=coef)
        pair = study.join(dict(records=[visible], excluded=[]), dict(records=[hidden], excluded=[]))['f1']
        prior = study.gamma_moments(mu, 1, 1)[0]/study.LOG2
        group = dict(known=visible['hidden'], hidden=[score+prior for score in visible['hidden']],
                     true_count_prior=prior, posterior=[0, 0, 0])
        for model, within in [('pooled_full', -.7), ('age_sep', -.3)]:
            scores, joint = study.model_scores(group, pair, study.MODELS[model], mu, False)
            self.assertAlmostEqual(scores[0]['count'], 0)
            self.assertAlmostEqual(scores[0]['mask'], within)
            self.assertAlmostEqual(joint, within)
        with self.assertRaises(AssertionError):
            study.join(dict(records=[dict(visible, visible=visible['visible']+[-4])], excluded=[]),
                       dict(records=[hidden], excluded=[]))
