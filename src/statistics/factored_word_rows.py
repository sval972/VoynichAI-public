"""Exact sparse-transition contractions for the existing word-frozen EOS law."""
from collections import Counter
from math import expm1, fsum, log

import numpy as np

from src.statistics.stopped_extent_words import WordRows
from src.statistics import stopped_word_stock
from tools.E2198_span import SparseSignLaw


class FactoredPrior:
    """Keep the original dense rows and their exact hierarchical factorization."""

    def __init__(self, texts, alphabet, audit=False):
        source = SparseSignLaw(texts, alphabet, audit)
        assert alphabet[-1] == " "
        self.alphabet = tuple(alphabet)
        self.index = source.index
        self.start = source.start
        self.count = source.count
        self.first_rows = np.array([source.first(b) for b in range(self.start + 1)])
        triples = sorted((a, b, c, count) for (a, b), counts in source.tri.items()
                         for c, count in counts.items())
        self.triple_a, self.triple_b, self.triple_c, self.triple_counts = (
            np.array(values, dtype=np.intp) for values in zip(*triples, strict=True)
        )
        shape = (self.start + 1, self.start + 1)
        self.triple_totals = np.zeros(shape, dtype=np.int64)
        np.add.at(self.triple_totals, (self.triple_a, self.triple_b), self.triple_counts)
        self.p = np.zeros((*shape, self.start))
        self.p[:] = 20 * self.first_rows[None, :, :]
        self.p[self.triple_a, self.triple_b, self.triple_c] += self.triple_counts
        self.p /= (20 + self.triple_totals[:, :, None])
        assert np.min(self.p) > 0 and np.max(abs(self.p.sum(axis=2) - 1)) < 1e-12
        self.table = source.export()


class FactoredWordRows(WordRows):
    """Evaluate the unchanged law using its backoff rows and sparse additions."""

    def __init__(self, prior, audit=False):
        super().__init__(prior, audit)
        self.page_triples = Counter()
        self.page_totals = np.zeros(self.p.shape[:2], dtype=np.int64)
        self.snapshot = None
        keep = prior.triple_c < self.glyphs
        self.fit_a = prior.triple_a[keep]
        self.fit_b = prior.triple_b[keep]
        self.fit_c = prior.triple_c[keep]
        self.fit_counts = prior.triple_counts[keep]

    def observe_word(self, word):
        a, b = self.a, self.b
        super().observe_word(word)
        for char in word + " ":
            c = self.law.index[char]
            self.page_triples[a, b, c] += 1
            self.page_totals[a, b] += 1
            a, b = b, c
        assert (a, b) == (self.a, self.b)
        self.snapshot = None

    def factors(self):
        if self.snapshot is None:
            page_denominator = 20 + self.page_totals
            fitted_denominator = 20 + self.law.triple_totals
            first_weight = 400 / (page_denominator * fitted_denominator)
            fitted_weight = 20 / (page_denominator * fitted_denominator)
            page_weight = 1 / page_denominator
            triples = [(a, b, c, n) for (a, b, c), n in self.page_triples.items()
                       if c < self.glyphs]
            arrays = tuple(np.array(column, dtype=np.intp) for column in zip(*triples, strict=True))
            if not triples:
                arrays = tuple(np.array([], dtype=np.intp) for _ in range(4))
            self.snapshot = first_weight, fitted_weight, page_weight, arrays
        return self.snapshot

    def harmonics(self, length):
        assert 1 <= length <= 512
        first_weight, fitted_weight, page_weight, page = self.factors()
        pa, pb, pc, pn = page
        terminal = self.p[:, :, self.space].copy()
        scale = float(terminal.max())
        values, scales = [terminal / scale], [log(scale)]
        for _ in range(length - 1):
            previous = values[-1]
            common = np.einsum("bc,bc->b", self.law.first_rows[:, :self.glyphs],
                               previous[:, :self.glyphs])
            current = first_weight * common[None, :]
            np.add.at(current, (self.fit_a, self.fit_b),
                      fitted_weight[self.fit_a, self.fit_b] * self.fit_counts *
                      previous[self.fit_b, self.fit_c])
            np.add.at(current, (pa, pb), page_weight[pa, pb] * pn * previous[pb, pc])
            scale = float(current.max())
            assert scale > 0 and np.isfinite(scale)
            values.append(current / scale)
            scales.append(scales[-1] + log(scale))
        return values, scales

    def forward_normalizer(self, length):
        assert 1 <= length <= 512
        first_weight, fitted_weight, page_weight, page = self.factors()
        pa, pb, pc, pn = page
        state = np.zeros(self.p.shape[:2])
        state[self.a, self.b] = 1
        scale = 0.
        for _ in range(length):
            following = np.zeros_like(state)
            common = (state * first_weight).sum(axis=0)
            following[:, :self.glyphs] = common[:, None] * self.law.first_rows[:, :self.glyphs]
            np.add.at(following, (self.fit_b, self.fit_c),
                      state[self.fit_a, self.fit_b] *
                      fitted_weight[self.fit_a, self.fit_b] * self.fit_counts)
            np.add.at(following, (pb, pc), state[pa, pb] * page_weight[pa, pb] * pn)
            total = float(following.sum())
            assert total > 0 and np.isfinite(total)
            state = following / total
            scale += log(total)
        return scale + log(fsum((state * self.p[:, :, self.space]).ravel()))


def compile_stock(stock, alphabet):
    compiled = stopped_word_stock.compile_stock(stock, alphabet)
    index = {char: i for i, char in enumerate(alphabet)}
    for width, group in compiled.items():
        levels = []
        parents = {"": 0}
        for size in range(1, width + 1):
            prefixes = sorted({word[:size] for word in group["words"]})
            levels.append(dict(
                parent=np.array([parents[prefix[:-1]] for prefix in prefixes], dtype=np.intp),
                a=np.array([index[prefix[-3]] for prefix in prefixes], dtype=np.intp) if size > 2 else None,
                b=np.array([index[prefix[-2]] for prefix in prefixes], dtype=np.intp) if size > 1 else None,
                c=np.array([index[prefix[-1]] for prefix in prefixes], dtype=np.intp)))
            parents = {prefix: i for i, prefix in enumerate(prefixes)}
        group["trie_levels"] = levels
    return compiled


def unfamiliar_probability(rows, compiled, width, audit=False):
    if not audit:
        return stopped_word_stock.unfamiliar_probability(rows, compiled, width)
    normalizer = rows.forward_normalizer(width)
    group = compiled.get(width)
    if group is None:
        return 1., normalizer, 0.
    probabilities = np.ones(1)
    scale = 0.
    for size, level in enumerate(group["trie_levels"], 1):
        a = rows.a if size == 1 else rows.b if size == 2 else level["a"]
        b = rows.b if size == 1 else level["b"]
        probabilities = probabilities[level["parent"]] * rows.p[a, b, level["c"]]
        factor = float(probabilities.max())
        assert factor > 0
        probabilities /= factor
        scale += log(factor)
    last = group["trie_levels"][-1]
    a = rows.b if width == 1 else last["b"]
    b = last["c"]
    known_log = scale + log(fsum(probabilities * rows.p[a, b, rows.space])) - normalizer
    assert known_log <= 1e-9, "KNOWN_STOCK_MASS_EXCEEDS_ONE"
    raw = -expm1(known_log)
    if len(group["words"]) == rows.glyphs ** width:
        assert abs(raw) < 1e-9
        return 0., normalizer, abs(raw)
    assert -1e-9 <= raw <= 1 + 1e-9
    probability = min(1., max(0., raw))
    return probability, normalizer, abs(probability - raw)
