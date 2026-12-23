from fractions import Fraction
import itertools
import math
import unittest

import numpy as np

from src.statistics.unspaced_repeat import audit_pairs, forward_moment
from tools.E1226 import outside_posteriors
from tools import E1228, E1229
from tests.test_unspaced_line_no_opening import model_fixture


def enumerate_masks(glyphs, weights, opening):
    n, cap, models = weights.shape
    masses = np.zeros((models, n-1))
    moments = np.zeros_like(masses)
    for count in range(2, n):
        for cuts in itertools.combinations(range(1, n), count):
            first = cuts[0]
            words = [glyphs[i:j] for i, j in zip(cuts, (*cuts[1:], n))]
            if first > len(opening) or any(len(word) > cap for word in words):
                continue
            repeats = sum(a == b for a, b in zip(words, words[1:]))
            log_mass = opening[first-1] + sum(weights[i, len(word)-1] for i, word in zip(cuts, words, strict=True))
            mass = np.exp(log_mass)
            masses[:, count-2] += mass
            moments[:, count-2] += mass * repeats
    return masses, moments


class UnspacedRepeatTests(unittest.TestCase):
    def test_group_scoring_matches_archived_opening_diagnostic(self):
        model = model_fixture()
        mu = Fraction(1)
        for audit in (False, True):
            reference = []
            records = []
            for i, glyphs in enumerate(([0, 0, 0, 1, 1], [0, 1, 0])):
                identity = dict(source_index=i, locus=str(i), group='f0', event_sha256='fixture', glyphs=len(glyphs))
                full, restricted, opening = E1228.line_spectra(glyphs, model, 1, audit)
                reference.append(dict(identity=identity, full=full, restricted=restricted, opening=opening))
                records.append(dict(observed=int(i == 0),
                                    spectra=E1229.line_spectra(dict(glyphs=glyphs, actual_first=1), model, audit)))
            old_rows, old_group = E1228.leaf_scores('f0', reference, mu, audit)
            for record, old in zip(records, old_rows, strict=True):
                record['old'] = old
            rows, group = E1229.group_scores(records, mu, old_group, audit)
            self.assertEqual(group['observed'], 1)
            self.assertTrue(all(value > 0 for value in rows[0]['expected'].values()))
            self.assertTrue(all(value == 0 for value in rows[1]['expected'].values()))

    def test_both_spectra_match_enumeration_for_all_binary_lines_of_length_six(self):
        rng = np.random.default_rng(27)
        opening = np.log([.17, .1])
        weights = np.log(rng.uniform(.05, .4, (6, 2, 2)))
        for glyphs in itertools.product('ab', repeat=6):
            expected = enumerate_masks(glyphs, weights, opening)
            for method in (forward_moment, audit_pairs):
                result = method(glyphs, weights, opening)
                np.testing.assert_allclose(np.exp(result), expected, atol=0, rtol=1e-13)

    def test_overlaps_count_and_opening_is_excluded(self):
        weights = np.zeros((4, 1, 2))
        opening = np.zeros(1)
        for method in (forward_moment, audit_pairs):
            for glyphs, repeats in (('aaaa', 2), ('aaba', 0), ('aabb', 1), ('abcd', 0)):
                mass, moment = method(glyphs, weights, opening)
                np.testing.assert_array_equal(np.exp(mass), [[0, 1, 0]] * 2)
                np.testing.assert_allclose(np.exp(moment), [[0, repeats, 0]] * 2, atol=1e-14, rtol=0)

    def test_repeat_moment_integrates_against_joint_hidden_counts(self):
        mu = Fraction(3, 2)
        beta = float(2/mu)
        opening = np.log([.12, .22, .07])
        glyphs = ['aaabbba', 'bbbaba', 'abaabb']
        rng = np.random.default_rng(42)
        weights = [np.log(rng.uniform(.08, .8, (len(line), 3, 2))) for line in glyphs]
        expected = [enumerate_masks(line, w, opening) for line, w in zip(glyphs, weights, strict=True)]
        weighted_repeat = np.zeros((len(glyphs), 2))
        normalizer = np.zeros(2)
        for counts in itertools.product(*(range(len(line)-1) for line in glyphs)):
            n = sum(counts)
            prior = math.factorial(n+1)*beta**2/(beta+len(glyphs))**(n+2)
            prior /= math.prod(math.factorial(k) for k in counts)
            masses = np.asarray([row[0][:, k] for row, k in zip(expected, counts, strict=True)])
            moments = np.asarray([row[1][:, k] for row, k in zip(expected, counts, strict=True)])
            normalizer += prior * masses.prod(axis=0)
            for i in range(len(glyphs)):
                weighted_repeat[i] += prior * moments[i] * np.delete(masses, i, axis=0).prod(axis=0)
        for audit, method in enumerate((forward_moment, audit_pairs)):
            result = [method(line, w, opening) for line, w in zip(glyphs, weights, strict=True)]
            for m in range(2):
                evidence, posterior = outside_posteriors([row[0][m] for row in result], mu, audit)
                self.assertAlmostEqual(math.exp(evidence), normalizer[m], places=13)
                for i, (mass, moment) in enumerate(result):
                    support = np.isfinite(moment[m])
                    value = np.exp(posterior[i][support] + moment[m, support] - mass[m, support]).sum()
                    self.assertAlmostEqual(value, weighted_repeat[i, m]/normalizer[m], places=13)
