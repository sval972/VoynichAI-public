"""Positive word-boundary sums with fixed line-edge glyphs."""

import numpy as np
from itertools import combinations


def terminal_paths(full, hazard, cap, first_continuing, second_only, audit):
    """Mass for each terminal pair, starting just after the first emission."""
    g = full.shape[2]
    interior = full[:g, :g]
    ending = interior * hazard[:g, :g]
    continuing = interior - ending
    second = full[g, :g].copy()
    if second_only is not None:
        second[:, np.arange(g) != second_only] = 0.
    mass = first_continuing[:, :, None] * second
    stops = mass * (1. if cap == 2 else hazard[g, :g])
    remaining = mass - stops
    yield stops
    for age in range(3, cap+1):
        terminal = ending if age < cap else interior
        if audit:
            stops = np.stack([remaining[:, :, right] @ terminal[:, right, :] for right in range(g)], axis=1)
            next_mass = np.stack([remaining[:, :, right] @ continuing[:, right, :] for right in range(g)], axis=1)
        else:
            stops = np.einsum('fpr,prc->frc', remaining, terminal)
            next_mass = np.einsum('fpr,prc->frc', remaining, continuing)
        yield stops
        remaining = next_mass


class EndpointWords:
    def __init__(self, full, hazard, cap, audit):
        self.full, self.hazard, self.cap, self.audit = full, hazard, cap, audit
        self.g = g = full.shape[2]
        assert cap >= 2
        first = full[:g, g]
        self.one = first * hazard[:g, g]
        self.survives = first - self.one
        self.terminal = np.zeros((cap+1, g, g, g))
        self.kernel = np.zeros((cap+1, g, g))
        self.kernel[1] = self.one
        for length, stops in enumerate(terminal_paths(full, hazard, cap, self.survives, None, audit), 2):
            self.terminal[length] = stops
            self.kernel[length] = stops.sum(axis=1)
        np.testing.assert_allclose(self.kernel.sum(axis=(0, 2)), 1., rtol=0, atol=1e-12)
        self.prefixes = {}

    def prefixed(self, prefix):
        if prefix not in self.prefixes:
            x = prefix[0]
            start = np.zeros((1, self.g))
            start[0, x] = 1.
            states = np.zeros((self.cap+1, self.g))
            next_glyph = prefix[1] if len(prefix) == 2 else None
            for length, stops in enumerate(terminal_paths(self.full, self.hazard, self.cap, start, next_glyph,
                                                         self.audit), 2):
                states[length] = stops[0].sum(axis=0)
            self.prefixes[prefix] = states
        return self.prefixes[prefix]

    def segment(self, length, prefix, suffix):
        if length == 1:
            assert not prefix or not suffix or prefix == suffix
            known = prefix or suffix
            if not known:
                return self.one
            result = np.zeros_like(self.one)
            x = known[0]
            result[:, x] = self.one[:, x]
            return result
        if prefix:
            mass = self.prefixed(prefix)[length]
            if suffix:
                assert len(prefix) == len(suffix) == 1
                end = np.zeros_like(mass)
                end[suffix[0]] = mass[suffix[0]]
                mass = end
            return self.survives[:, prefix[0], None] * mass
        if not suffix:
            return self.kernel[length]
        result = np.zeros_like(self.one)
        x = suffix[-1]
        result[:, x] = (self.terminal[length, :, suffix[0], x] if len(suffix) == 2 else self.kernel[length, :, x])
        return result

    def exact_word(self, glyphs):
        first = glyphs[0]
        if len(glyphs) == 1:
            return self.one[:, first]
        mass = self.survives[:, first].copy()
        for i, glyph in enumerate(glyphs[1:], 1):
            older = glyphs[i-2] if i >= 2 else self.g
            cell = (older, glyphs[i-1], glyph)
            stop = 1. if i+1 == self.cap else self.hazard[cell]
            mass *= self.full[cell] * (stop if i+1 == len(glyphs) else 1.-stop)
        return mass


def endpoint_spectrum(words, length, first, last, audit):
    """Mass of endpoints and length for each compatible tail word count."""
    assert length >= 3 and len(first) == len(last) == 2
    if length <= 4:
        assert length == 4 or first[1] == last[0]
        glyphs = first[:length-2] + last
        result = np.zeros(length-2)
        for count in range(3, length+1):
            for cuts in combinations(range(1, length), count-1):
                bounds = (0, *cuts, length)
                if any(end-start > words.cap for start, end in zip(bounds, bounds[1:])):
                    continue
                mass = 1.
                for start, end in zip(bounds, bounds[1:]):
                    probability = words.exact_word(glyphs[start:end])
                    mass *= probability[glyphs[start-1]] if start else probability.mean()
                result[count-3] += mass
        return result
    state = np.zeros((length+1, length+1, words.g))
    if audit:
        state[length, 0] = 1.
    else:
        state[0, 0] = 1./words.g
    starts = range(length-1, -1, -1) if audit else range(length)
    for start in starts:
        for end in range(start+1, min(length, start+words.cap)+1):
            # A word touching both prescribed edges is possible with >=3
            # words only if it leaves one glyph on each side.
            prefix = first[start:min(2, end)] if start < 2 else ()
            suffix = last[max(0, start-(length-2)):end-(length-2)] if end > length-2 else ()
            if prefix and suffix and (start != 1 or end != length-1):
                continue
            matrix = words.segment(end-start, prefix, suffix)
            if audit:
                state[start, 1:length-start+1] += state[end, :length-start] @ matrix.T
            else:
                state[end, 1:start+2] += state[start, :start+1] @ matrix
    final = state[0].mean(axis=1) if audit else state[length].sum(axis=1)
    return final[3:]


def continuous_endpoints(table, length, first, last, audit):
    """Log2 probability of both endpoint pairs in an order-two glyph chain."""
    size = table.shape[2]
    start = table[size, size, first[0]] + table[size, first[0], first[1]]
    transitions = np.exp2(table[:size, :size])
    if audit:
        mass = np.zeros((size, size))
        mass[last] = 1.
        for _ in range(length-2):
            mass = np.einsum('abc,bc->ab', transitions, mass)
        terminal = mass[first]
    else:
        mass = np.zeros((size, size))
        mass[first] = 1.
        for _ in range(length-2):
            mass = np.einsum('ab,abc->bc', mass, transitions)
        terminal = mass[last]
    assert 0. < terminal <= 1. + 1e-12
    return float(start + np.log2(terminal))
