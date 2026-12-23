"""Owned exact and pipeline checks for the glyph-blind placement law."""

from itertools import product
import json
from math import prod
import unittest

from tests.test_single_cut_odds import fixture
from tools import E1276 as study


class LengthMatchedCutOddsTests(unittest.TestCase):
    def test_role_weighted_compositions(self):
        weights = dict(first=[2, 3, 7], interior=[1, 4, 8], last=[3, 2, 6])
        for k in (3, 4, 5):
            for n in range(k, k*3+1):
                expected = sum(prod(weights[r][length-1] for r, length in zip(study.roles(seq), seq, strict=True))
                               for seq in product(range(1, 4), repeat=k) if sum(seq) == n)
                self.assertEqual(study.coefficient(n, k, weights, True), expected)
                self.assertEqual(study.coefficient(n, k, weights, False), expected)
        self.assertEqual(study.placement([2, 1, 3], weights, False),
                         (3*1*6, study.coefficient(6, 3, weights, True)))

    def test_uniform_roles_are_uniform_placements(self):
        weights = dict.fromkeys(study.ROLES, [1]*4)
        for n in range(3, 17):
            for k in (3, 4):
                self.assertEqual(study.coefficient(n, k, weights, True), study.prior.mask_count(n, k, 4, False))

    def test_training_ignores_glyph_identity(self):
        ident = dict(source_index=0, locus='f100r.1', page='f100r', group='f100', fold=0)
        a = study.prior.paired.projected([dict(ident, line='o ae eor aaor')], False)[0].values()
        b = study.prior.paired.projected([dict(ident, line='e oo aaa reoo')], True)[0].values()
        self.assertEqual(study.fit_weights(a, False), study.fit_weights(b, True))

    def pipeline(self, disputes):
        frames = fixture(disputes)
        expected = (160+disputes, disputes, min(disputes, 20), disputes)
        saved = study.prior.run(False, frames.__getitem__, lambda: None, expected)
        p, a = [study.run(audit, frames.__getitem__, saved, lambda: None, expected) for audit in (False, True)]
        study.base.near(a, json.loads(json.dumps(p)))
        rp = study.receipt(p, False, {'owned-producer': 'digest'}, ['owned'], 0.)
        ra = study.receipt(a, True, {'owned-auditor': 'digest'}, ['owned'], 0.)
        self.assertEqual(rp['status'], 'COMPLETE')
        self.assertEqual(ra['status'], 'AUDIT_PASS')
        for k in ('outcome', 'diagnostic', 'support', 'summaries'):
            study.base.near(ra[k], json.loads(json.dumps(rp))[k])
        return p, saved

    def test_full_pipeline_archive_identity_and_telescoping(self):
        p, saved = self.pipeline(50)
        r = p['results']['paired']
        self.assertEqual(len(r['scored']), 50)
        for row in r['scored']:
            m = row['metrics']
            self.assertAlmostEqual(m['word_length']+m['length_count'], m['word_count'])
        original = saved['results']['paired']['scored'][0]
        original['extra_cut'] += 1
        with self.assertRaises(AssertionError):
            study.run(False, fixture(50).__getitem__, saved, lambda: None, (210, 50, 20, 50))

    def test_support_refuses_scores(self):
        p, _ = self.pipeline(3)
        self.assertEqual(p['outcome'], 'UNASSESSABLE_SINGLE_CUT_SUPPORT')
        self.assertFalse(p['summaries'])
