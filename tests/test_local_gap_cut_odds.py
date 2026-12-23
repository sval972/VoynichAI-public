"""Owned checks for the length plus short-gap model."""

from itertools import accumulate, product
import json
from math import exp, log, prod
import unittest

from tests.test_single_cut_odds import fixture
from tools import E1277 as study


class LocalGapCutOddsTests(unittest.TestCase):
    def test_weighted_partitions_match_exhaustive_paths(self):
        weights = dict(first=[2, 3, 7], interior=[1, 4, 8], last=[3, 2, 6])
        logs = {r: list(map(log, xs)) for r, xs in weights.items()}
        for n in range(3, 10):
            gap_weights = [1., *[.4+i/5 for i in range(1, n)], 1.]
            gaps = list(map(log, gap_weights))
            for k in range(3, min(n, 5)+1):
                expected = sum(
                    prod(weights[r][j-1] for r, j in zip(study.length.roles(seq), seq, strict=True))
                    * prod(gap_weights[x] for x in list(accumulate(seq))[:-1])
                    for seq in product(range(1, 4), repeat=k) if sum(seq) == n)
                if expected:
                    for audit in (False, True):
                        p = study.normalizer(n, k, logs, gaps, audit)
                        self.assertAlmostEqual(exp(p)/expected, 1)

    def test_neutral_gap_factors_reproduce_length_law(self):
        weights = dict(first=[3, 2, 1], interior=[1, 5, 3], last=[4, 3, 2])
        logs = {r: list(map(log, xs)) for r, xs in weights.items()}
        gaps = study.log_gap_odds([.5]*7)
        expected = log(study.length.coefficient(8, 4, weights, False))
        self.assertAlmostEqual(study.normalizer(8, 4, logs, gaps, True), expected)
        self.assertAlmostEqual(study.normalizer(8, 4, logs, gaps, False), expected)

    def test_existing_gap_fitter_matches_oracle(self):
        words = [('a', 'o'), ('e', 'r'), ('a', 'e')]
        fit = study.GraphicGaps([words, words])
        reference = study.gap_audit.gap_counts([words, words])
        glyphs = tuple(g for w in words for g in w)
        self.assertEqual(fit.snapshot(), reference)
        self.assertEqual(fit.probabilities(glyphs), study.gap_audit.gap_probabilities(reference, glyphs))

    def pipeline(self, disputes):
        frames = fixture(disputes)
        expected = (160+disputes, disputes, min(disputes, 20), disputes)
        read = frames.__getitem__
        budget = lambda: None
        prior = study.prior.run(False, read, budget, expected)
        old = study.length.run(False, read, prior, budget, expected)
        p, a = [study.run(audit, read, old, budget, expected) for audit in (False, True)]
        study.base.near(a, json.loads(json.dumps(p)))
        rp = study.receipt(p, False, {'owned-producer': 'digest'}, ['owned'], 0.)
        ra = study.receipt(a, True, {'owned-auditor': 'digest'}, ['owned'], 0.)
        self.assertEqual(rp['status'], 'COMPLETE')
        self.assertEqual(ra['status'], 'AUDIT_PASS')
        for k in ('outcome', 'diagnostic', 'support', 'summaries'):
            study.base.near(ra[k], json.loads(json.dumps(rp))[k])
        return p

    def test_full_path_and_archived_contrasts(self):
        result = self.pipeline(50)
        for row in result['results']['paired']['scored']:
            m = row['metrics']
            self.assertAlmostEqual(m['word_local']+m['local_length'], m['word_length'])
            self.assertAlmostEqual(sum(row['local_alternative_probability']), 1)

    def test_failed_support_has_no_scores(self):
        result = self.pipeline(3)
        self.assertEqual(result['outcome'], 'UNASSESSABLE_SINGLE_CUT_SUPPORT')
        self.assertFalse(result['summaries'])
