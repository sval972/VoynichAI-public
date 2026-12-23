from itertools import combinations, product
from fractions import Fraction
import unittest

import numpy as np

from src.statistics.endpoint_conditioning import EndpointWords, continuous_endpoints, endpoint_spectrum
from src.statistics.directional_length import word_lengths
from tests.test_directional_length import tiny_law, word_mass
from tools import E1232 as continuous
from tools import E1234


class EndpointConditioningTests(unittest.TestCase):
    def test_endpoint_word_spectra_match_exhaustive_including_overlaps_and_bridge(self):
        full, hazard = tiny_law()
        for cap in (2, 4, 6):
            for length in (3, 4, 5, 6, 8):
                first, last = (0, 1), (1, 0)
                expected = np.zeros(length-2)
                for glyphs in product(range(2), repeat=length):
                    if glyphs[:2] != first or glyphs[-2:] != last:
                        continue
                    for count in range(3, length+1):
                        for cuts in combinations(range(1, length), count-1):
                            bounds = (0, *cuts, length)
                            if any(end-start > cap for start, end in zip(bounds, bounds[1:])):
                                continue
                            mass = 1.
                            for start, end in zip(bounds, bounds[1:]):
                                part = glyphs[start:end]
                                mass *= (word_mass(glyphs[start-1], part, full, hazard, cap) if start
                                         else sum(word_mass(p, part, full, hazard, cap) for p in range(2))/2)
                            expected[count-3] += mass
                for audit in (False, True):
                    words = EndpointWords(full, hazard, cap, audit)
                    np.testing.assert_allclose(words.kernel, word_lengths(full, hazard, cap, audit), atol=1e-15, rtol=0)
                    actual = endpoint_spectrum(words, length, first, last, audit)
                    np.testing.assert_allclose(actual, expected, atol=0, rtol=1e-13)

    def test_continuous_endpoint_mass_matches_enumeration(self):
        table = continuous.fit_sequences([[0, 0, 1, 0], [1, 1, 0, 1]], 2, False)
        first, last = (0, 1), (1, 0)
        for length in (3, 4, 5, 8):
            expected = sum(2**continuous.score(line, table, 2, False) for line in product(range(2), repeat=length)
                           if line[:2] == first and line[-2:] == last)
            for audit in (False, True):
                actual = 2**continuous_endpoints(table, length, first, last, audit)
                self.assertAlmostEqual(actual, expected, places=14)

    def test_leaf_conditioning_includes_fully_known_lines_in_shared_count_law(self):
        full, hazard = tiny_law()
        lines = [(0, 1, 0), (1, 1, 0, 0, 1, 0)]
        cap = 4
        mu = Fraction(3, 2)
        for audit in (False, True):
            words = [EndpointWords(full, h, cap, audit) for h in (hazard, 1.-hazard)]
            tables = [continuous.fit_sequences(training, 2, audit)
                      for training in (lines, [line[::-1] for line in lines])]
            totals = [0., 0.]
            records = []
            for glyphs in lines:
                old = [continuous.score(line, table, 2, audit)
                       for line, table in zip((glyphs, glyphs[::-1]), tables, strict=True)]
                coeffs, edge, given = E1234.line_record(glyphs, words, tables, old, audit)
                totals = [a+b for a, b in zip(totals, old, strict=True)]
                records.append(dict(coefficients=coeffs, glyphs=len(glyphs),
                                    continuous_endpoint=edge, continuous_conditional=given))
            event = E1234.count_model.gamma_group([row['coefficients'] for row in records], mu, audit, lambda: None)
            word = dict(parts=dict(raw=[v-1. for v in event], length=[v+.5 for v in event]), gains={'length': event[1]-event[0]},
                        glyphs=9, lines=2)
            control = dict(continuous=totals, glyphs=9, lines=2)
            actual = E1234.group_score('toy', records, word, control, mu, audit, lambda: None)
            np.testing.assert_allclose(actual['word_conditional'], [-1., -1.])
            np.testing.assert_allclose(records[0]['continuous_conditional'], [0., 0.], atol=1e-14, rtol=0)
            self.assertAlmostEqual(actual['gains']['word_endpoint'], 0.)
