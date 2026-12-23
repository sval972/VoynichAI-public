"""Owned rank, boundary, and matched reuse checks."""

from fractions import Fraction
from math import log2
import json
import unittest

from tests.test_count_weighted_reuse import fixture
from tools import E1198, E1283 as study


class OlderWordRecencyTests(unittest.TestCase):
    def test_latest_occurrence_excludes_a_more_distant_duplicate(self):
        a, b, c, d = [('a',), ('b',), ('c',), ('d',)]
        words = [a, b, c, a, d, c, a]
        p = list(study.older_targets(words, False))
        self.assertEqual(p, list(study.older_targets(words, True)))
        self.assertEqual(p, [(5, c, 'd', [(c, 2), (b, 1)]), (6, a, 'c', [(a, 3), (b, 1)])])

    def test_reversal_has_exact_same_mass_and_concentration(self):
        for k in range(2, 30):
            p = [study.rank_mass(k, r, False) for r in range(1, k+1)]
            self.assertEqual(p, [study.rank_mass(k, r, True) for r in range(1, k+1)])
            recent = [x['recent'] for x in p]
            old = [x['old'] for x in p]
            self.assertEqual(recent, old[::-1])
            self.assertEqual(sum(recent), Fraction(1))
            self.assertEqual(sum(x['type'] for x in p), Fraction(1))

    def test_mixture_reuses_equal_mass_and_preserves_unseen(self):
        p = [.2, .3, .15, .35]
        for audit in (False, True):
            rows = [study.mixture(log2(q), 3, rank, audit)
                    for q, rank in zip(p, [1, 2, 3, None], strict=True)]
            for m in study.MODELS:
                self.assertAlmostEqual(sum(2**r[m] for r in rows), 1.)
                self.assertAlmostEqual(sum(2**r[m] for r in rows[:3]),
                                       (1-float(study.RATE))*.65+float(study.RATE))
            self.assertEqual(len(set(rows[-1].values())), 1)
            self.assertGreater(rows[0]['recent'], rows[0]['old'])

    def pipeline(self, groups):
        frame, original, aged = fixture(groups)
        for row in frame:
            row['line'] = 'ao eo io lo eo'
        lines, _ = study.base.project(frame, False)
        fit = E1198.fit(lines, False)
        aged['rows'] = [E1198.score(row, fit, False) for row in lines]
        p, a = [study.run(audit, lambda _: (frame, original, aged), lambda: None) for audit in (False, True)]
        study.base.near(a, json.loads(json.dumps(p)))
        rp = study.receipt(p, False, {'owned-producer': 'digest'}, ['owned'], 0.)
        ra = study.receipt(a, True, {'owned-auditor': 'digest'}, ['owned'], 0.)
        self.assertEqual(rp['status'], 'COMPLETE')
        self.assertEqual(ra['status'], 'AUDIT_PASS')
        for k in ('outcome', 'support', 'summaries'):
            study.base.near(ra[k], json.loads(json.dumps(rp))[k])
        return p

    def test_full_pipeline_detects_known_recent_target(self):
        p = self.pipeline(25)
        self.assertEqual(p['outcome'], 'RECENT_RECENCY_ADVANTAGE')
        for r in p['results'].values():
            self.assertEqual(r['support']['reused'], 200)

    def test_support_refuses_scores(self):
        p = self.pipeline(4)
        self.assertEqual(p['outcome'], 'UNASSESSABLE_RECENCY_SUPPORT')
        self.assertFalse(p['summaries'])
