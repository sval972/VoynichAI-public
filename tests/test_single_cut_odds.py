"""Owned controls for count-charged insert/omit odds."""

from fractions import Fraction
from itertools import product
import json
from math import exp, lgamma, log
import unittest

import numpy as np

from tools import E1275 as study


def fixture(disputes):
    rows = {v: [] for v in study.base.VIEWS}
    for g in range(20):
        group, page = f'f{100+g}', f'f{100+g}r'
        for n in range(8):
            ident = dict(source_index=8*g+n, locus=f'{page}.{n+1}', page=page, group=group, fold=g % 5)
            for v in rows:
                rows[v].append(dict(ident, line='ao eo or ar ae'))
    for n in range(disputes):
        g = n % 20
        group, page = f'f{100+g}', f'f{100+g}r'
        ident = dict(source_index=160+n, locus=f'{page}.{9+n//20}', page=page, group=group, fold=g % 5)
        for i, v in enumerate(rows):
            line = 'a o eo or ar ae' if i == n % 2 else 'ao eo or ar ae'
            rows[v].append(dict(ident, line=line))
    return rows


class SingleCutOddsTests(unittest.TestCase):
    def test_bounded_compositions(self):
        for k in range(1, 5):
            for n in range(1, 13):
                expected = sum(sum(parts) == n for parts in product(range(1, 4), repeat=k))
                self.assertEqual(study.mask_count(n, k, 3, False), expected)
                self.assertEqual(study.mask_count(n, k, 3, True), expected)

    def test_shared_count_posterior_against_direct_enumeration(self):
        spectra = [np.log([.2, .1]), np.log([.3, .4, .05])]
        mu = Fraction(3, 2)
        beta = float(2/mu)
        raw = np.array([[exp(a+b+lgamma(i+j+2)+2*log(beta)-(i+j+2)*log(beta+2)
                             -lgamma(i+1)-lgamma(j+1))
                         for j, b in enumerate(spectra[1])] for i, a in enumerate(spectra[0])])
        for audit in (False, True):
            evidence, counts = study.opened.outside_posteriors(spectra, mu, audit)
            self.assertAlmostEqual(exp(evidence), raw.sum())
            np.testing.assert_allclose(np.exp(counts[0]), raw.sum(axis=1)/raw.sum())
            np.testing.assert_allclose(np.exp(counts[1]), raw.sum(axis=0)/raw.sum())

    def test_odds_charge_count_and_cancel_it_in_increment(self):
        posterior = np.log([.7, .3])
        counts = [[1, 2, 3], [1, 3]]
        spectra = np.log([.03, .02])
        fixed = np.log([.004, .006])
        result = study.odds(5, counts, posterior, spectra, fixed, False)
        self.assertAlmostEqual(result['metrics']['posterior_count_ratio'], log(.3/.7, 2))
        self.assertAlmostEqual(result['metrics']['word_placement_ratio'], 0)
        self.assertAlmostEqual(result['metrics']['increment'], -log(6/4, 2))
        self.assertAlmostEqual(result['alternative_probability']['word'][0], .3)
        self.assertEqual(result, study.odds(5, counts, posterior, spectra, fixed, True))

    def test_lattice_spectra_against_fixed_mask_enumeration(self):
        table = np.log(np.full((6, 6), .25))
        for i in range(6):
            table[i, 6-i:] = -np.inf
        for audit in (False, True):
            scores = study.spectrum(table, audit)
            for count in range(3, 7):
                expected = study.mask_count(6, count, 6, audit)*(.25**count)
                self.assertAlmostEqual(exp(scores[count-3]), expected)

    def verify_pipeline(self, disputes):
        frames = fixture(disputes)
        args = (frames.__getitem__, lambda: None, (160+disputes, disputes, min(disputes, 20), disputes))
        p, a = [study.run(audit, *args) for audit in (False, True)]
        study.base.near(a, json.loads(json.dumps(p)))
        rp = study.receipt(p, False, {'owned-producer': 'digest'}, ['owned'], 0.)
        ra = study.receipt(a, True, {'owned-auditor': 'digest'}, ['owned'], 0.)
        self.assertEqual(rp['status'], 'COMPLETE')
        self.assertEqual(ra['status'], 'AUDIT_PASS')
        for key in ('outcome', 'support', 'summaries'):
            study.base.near(ra[key], json.loads(json.dumps(rp))[key])
        return p

    def test_full_mask_odds_and_fold_isolation(self):
        result = self.verify_pipeline(50)
        r = result['results']['paired']
        self.assertEqual(len(r['scored']), 50)
        for record in r['scored']:
            self.assertNotIn(record['group'], r['fits'][record['fold']]['groups'])

    def test_low_support_emits_no_score(self):
        result = self.verify_pipeline(3)
        self.assertEqual(result['outcome'], 'UNASSESSABLE_SINGLE_CUT_SUPPORT')
        self.assertFalse(result['summaries'])
