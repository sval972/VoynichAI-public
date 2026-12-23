"""Proper fitting-frequency production under the shared calibrated vocabulary law."""
from collections import defaultdict
from math import log

import numpy as np

from src.statistics.shared_vocabulary_reuse import conditional_fresh_draw
from src.statistics.two_scale_reuse import fit_weights, log_mixture
from src.statistics.vocabulary_tilt import compile_stock


class FrequencyIndex:
    """Fixed complete-form counts learned exclusively from fitting observations."""

    def __init__(self, counts, alphabet):
        assert alphabet[-1] == " " and len(set(alphabet)) == len(alphabet)
        letters = set(alphabet[:-1])
        assert all(word and set(word) <= letters and type(count) is int and count > 0
                   for word, count in counts.items())
        self.counts = dict(counts)
        self.stock = frozenset(counts)
        self.compiled = compile_stock(self.stock, alphabet)
        grouped = defaultdict(list)
        for word in sorted(counts):
            grouped[len(word)].append(word)
        self.groups = {}
        for width, words in grouped.items():
            weights = [counts[word] for word in words]
            self.groups[width] = dict(words=words, weights=weights, total=sum(weights))
        self.positive_count_cells = len(counts)
        self.conditional_frequency_degrees = len(counts)-len(self.groups)


class FrequencyKernel:
    """Mix fresh spelling with a fixed empirical distribution inside known class."""

    def __init__(self, fresh, index):
        self.fresh = fresh
        self.index = index

    def component_logs(self, word, offset):
        assert len(word) == self.fresh.width
        fresh = self.fresh.log_probability(word, self.index.stock, offset)
        empirical = fresh
        if word in self.index.stock:
            _, normalizer = self.fresh.adjusted(offset)
            group = self.index.groups[self.fresh.width]
            empirical = (self.fresh.log_known-normalizer+
                         log(self.index.counts[word]/group["total"]))
        return np.array([fresh, -np.inf, empirical])

    def log_probability(self, word, offset, weights):
        assert weights[1] == 0
        return log_mixture(self.component_logs(word, offset), weights)

    def draw(self, offset, weights, rng):
        assert weights[1] == 0
        unfamiliar, _ = self.fresh.adjusted(offset)
        unknown = rng.random() < unfamiliar
        component = rng.choices(range(3), weights=weights, k=1)[0]
        group = self.index.groups.get(self.fresh.width)
        fallback = component == 2 and (unknown or group is None)
        if component == 2 and not fallback:
            word = rng.choices(group["words"], weights=group["weights"], k=1)[0]
            attempts, complement = 0, False
        else:
            word, attempts, complement = conditional_fresh_draw(
                self.fresh, unknown, self.index.stock, rng)
        assert len(word) == self.fresh.width
        assert (word not in self.index.stock) == unknown
        return dict(word=word, channel=component, lexical_fallback=fallback,
                    base_attempts=attempts, positive_complement=complement)


def fit_frequency(cases, components):
    """Use the established positive12step estimator on indices0fresh and2frequency."""
    return fit_weights(cases, components, "WORD")
