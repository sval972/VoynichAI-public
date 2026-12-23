import itertools
import math
import unittest
from fractions import Fraction

import numpy as np

from src.statistics.directional_length import line_length_spectra, word_lengths
from tools import E1231


def tiny_law():
    rng = np.random.default_rng(1231)
    full = rng.uniform(.1, 1., (3, 3, 2))
    full /= full.sum(axis=2, keepdims=True)
    full[-1, -1] = 0.
    return full, rng.uniform(.1, .9, full.shape)


def word_mass(previous, word, full, hazard, cap):
    g = full.shape[2]
    context = previous, g
    mass = 1.
    for i, glyph in enumerate(word, 1):
        address = (*context, glyph)
        ending = 1. if i == cap else hazard[address]
        mass *= full[address] * (ending if i == len(word) else 1.-ending)
        context = context[1], glyph
    return mass


class DirectionalLengthTests(unittest.TestCase):
    def test_word_kernels_match_all_glyph_sequences(self):
        full, hazard = tiny_law()
        for cap in (1, 2, 5):
            expected = np.zeros((cap+1, 2, 2))
            for previous, length in itertools.product(range(2), range(1, cap+1)):
                for word in itertools.product(range(2), repeat=length):
                    expected[length, previous, word[-1]] += word_mass(previous, word, full, hazard, cap)
            for audit in (False, True):
                np.testing.assert_allclose(word_lengths(full, hazard, cap, audit), expected,
                                           atol=1e-15, rtol=0)

    def test_length_spectra_match_complete_small_line_enumeration(self):
        full, hazard = tiny_law()
        cap, maximum = 3, 7
        expected = np.zeros((maximum+1, maximum-2))
        for n in range(3, maximum+1):
            for count in range(2, n):
                for cuts in itertools.combinations(range(1, n), count):
                    starts, ends = (0, *cuts), (*cuts, n)
                    if any(j-i > cap for i, j in zip(starts, ends, strict=True)):
                        continue
                    for glyphs in itertools.product(range(2), repeat=n):
                        opening = sum(word_mass(p, glyphs[:cuts[0]], full, hazard, cap) for p in range(2))/2
                        mass = opening
                        for i, j in zip(starts[1:], ends[1:], strict=True):
                            mass *= word_mass(glyphs[i-1], glyphs[i:j], full, hazard, cap)
                        expected[n, count-2] += mass
        for audit in (False, True):
            result = np.exp(line_length_spectra(word_lengths(full, hazard, cap, audit), maximum, audit))
            np.testing.assert_allclose(result, expected, atol=1e-15, rtol=1e-13)

    def test_shared_gamma_length_conditioning_and_decomposition(self):
        mu = Fraction(3, 2)
        beta = float(2/mu)
        lengths = (5, 6, 4)
        full, hazard = tiny_law()
        raw = [-30., -28.]
        for audit in (False, True):
            kernels = [word_lengths(full, stop, 4, audit) for stop in (hazard, 1.-hazard)]
            spectra = [line_length_spectra(k, max(lengths), audit) for k in kernels]
            expected = np.zeros(2)
            for counts in itertools.product(*(range(n-2) for n in lengths)):
                total = sum(counts)
                prior = math.factorial(total+1)*beta**2/(beta+len(lengths))**(total+2)
                prior /= math.prod(math.factorial(k) for k in counts)
                for i, table in enumerate(spectra):
                    expected[i] += prior*math.exp(sum(table[n, k] for n, k in zip(lengths, counts, strict=True)))
            parts, gains = E1231.leaf_components(lengths, spectra, mu, raw, audit, lambda: None)
            np.testing.assert_allclose(parts['length'], np.log2(expected), rtol=0, atol=1e-12)
            self.assertAlmostEqual(gains['conditional'] + gains['length'], gains['raw'])
