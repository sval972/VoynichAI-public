"""EOS-conditioned word snapshots and exact finite-extent renewal laws."""
from collections import Counter
from math import fsum, log
import numpy as np

MAX_EXTENT = 512
STRENGTH = 20


class WordRows:
    """Freeze page transition rows within a word, then observe its EOS."""

    def __init__(self, law, audit=False):
        self.law = law
        self.audit = audit
        self.glyphs = law.start-1
        assert law.alphabet[-1] == " "
        self.space = self.glyphs
        self.letters = tuple(range(self.glyphs))
        self.counts = np.zeros_like(law.p, dtype=np.int64)
        self.p = law.p.copy()
        self.reset_context()

    def reset_context(self):
        self.a = self.b = self.law.start

    def observe_word(self, word):
        for char in word+" ":
            c = self.law.index[char]
            self.counts[self.a, self.b, c] += 1
            row = self.counts[self.a, self.b]
            self.p[self.a, self.b] = (STRENGTH*self.law.p[self.a, self.b]+row)/(STRENGTH+int(row.sum()))
            self.a, self.b = self.b, c

    def harmonics(self, length):
        assert 1 <= length <= MAX_EXTENT
        terminal = self.p[:, :, self.space].copy()
        scale = float(terminal.max())
        values = [terminal/scale]
        scales = [log(scale)]
        for _ in range(length-1):
            if self.audit:
                current = (self.p[:, :, :self.glyphs]*values[-1][None, :, :self.glyphs]).sum(axis=2)
            else:
                current = np.einsum("abc,bc->ab", self.p[:, :, :self.glyphs], values[-1][:, :self.glyphs])
            scale = float(current.max())
            assert scale > 0 and np.isfinite(scale)
            values.append(current/scale)
            scales.append(scales[-1]+log(scale))
        return values, scales

    def distribution(self, a, b, remaining, harmonics=None):
        weights = self.p[a, b, :self.glyphs].copy()
        if harmonics is not None:
            weights *= harmonics[remaining-1][b, :self.glyphs]
        denominator = fsum(weights) if self.audit else float(weights.sum())
        assert denominator > 0
        return weights/denominator

    def probability_pair(self, word):
        """Compute both laws from one snapshot before changing its counts."""
        assert word and " " not in word and len(word) <= MAX_EXTENT
        harmonics, scales = self.harmonics(len(word))
        a, b = self.a, self.b
        initial = a, b
        erased, stopped, raw = [], [], []
        for position, char in enumerate(word):
            c = self.law.index[char]
            remaining = len(word)-position
            erased.append(log(float(self.distribution(a, b, remaining)[c])))
            stopped.append(log(float(self.distribution(a, b, remaining, harmonics)[c])))
            raw.append(log(float(self.p[a, b, c])))
            a, b = b, c
        initial_weights = self.p[initial][:self.glyphs]*harmonics[len(word)-1][initial[1], :self.glyphs]
        normalizer = log(fsum(initial_weights))+scales[len(word)-1]
        direct = fsum(raw)+log(float(self.p[a, b, self.space]))-normalizer
        assert abs(fsum(stopped)-direct) < 1e-9
        self.observe_word(word)
        return fsum(erased), fsum(stopped)

    def draw_word(self, length, stopped, rng):
        harmonics = self.harmonics(length)[0] if stopped else None
        a, b = self.a, self.b
        word = []
        for remaining in range(length, 0, -1):
            probability = self.distribution(a, b, remaining, harmonics)
            c = rng.choices(self.letters, weights=probability, k=1)[0]
            word.append(self.law.alphabet[c])
            a, b = b, c
        value = "".join(word)
        self.observe_word(value)
        return value


class ExtentLaw:
    """Condition a geometrically stopped width renewal on total literal N."""

    def __init__(self, counts, records, max_extent=MAX_EXTENT):
        self.counts = Counter(counts)
        self.total = sum(self.counts.values())
        assert 0 < records <= self.total and 1 <= max_extent <= MAX_EXTENT
        assert all(type(width) is int and width >= 1 and count >= 0 for width, count in self.counts.items())
        self.rho = (records+1)/(self.total+2)
        self.max_extent = max_extent
        self.width = np.array([0.]+[(self.counts[length]+2.0**(-length))/(self.total+1)
                                   for length in range(1, max_extent+1)])
        self.partition = np.zeros(max_extent+1)
        self.count_moment = np.zeros(max_extent+1)
        self.local_expected = np.zeros(max_extent+1)
        for remaining in range(1, max_extent+1):
            final = self.rho*self.width[remaining]
            continuation = [(length, remaining-length-1) for length in range(1, remaining-1)]
            self.partition[remaining] = final+(1-self.rho)*fsum(
                self.width[length]*self.partition[after] for length, after in continuation)
            self.count_moment[remaining] = final+(1-self.rho)*fsum(
                self.width[length]*(self.partition[after]+self.count_moment[after])
                for length, after in continuation)
            assert self.partition[remaining] > 0 and np.isfinite(self.partition[remaining])
            allowed = [length for length, _ in continuation]+[remaining]
            denominator = fsum(self.width[length] for length in allowed)
            self.local_expected[remaining] = 1+fsum(
                self.width[length]*self.local_expected[after]/denominator
                for length, after in continuation)

    def weights(self, remaining, stopped):
        assert 1 <= remaining <= self.max_extent
        allowed = tuple(range(1, remaining-1))+(remaining,)
        if stopped:
            values = tuple((self.rho*self.width[length] if length == remaining else
                           (1-self.rho)*self.width[length]*self.partition[remaining-length-1])
                           for length in allowed)
            assert abs(fsum(values)/self.partition[remaining]-1) < 1e-12
        else:
            values = tuple(float(self.width[length]) for length in allowed)
        return allowed, values

    def log_probability(self, length, remaining, stopped):
        assert length == remaining or 1 <= length <= remaining-2
        _, weights = self.weights(remaining, stopped)
        if stopped:
            numerator = (self.rho*self.width[length] if length == remaining else
                         (1-self.rho)*self.width[length]*self.partition[remaining-length-1])
        else:
            numerator = self.width[length]
        return log(float(numerator))-log(fsum(weights))

    def draw(self, remaining, stopped, rng):
        allowed, weights = self.weights(remaining, stopped)
        return rng.choices(allowed, weights=weights, k=1)[0]

    def expected_words(self, extent, stopped):
        assert 1 <= extent <= self.max_extent
        return float(self.count_moment[extent]/self.partition[extent]) if stopped else float(self.local_expected[extent])
