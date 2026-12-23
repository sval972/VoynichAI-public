"""Normalized vocabulary-odds adjustment of the frozen fixed-width word law."""
from collections import Counter, defaultdict
from math import exp, expm1, fsum, isfinite, log

import numpy as np

from src.statistics.stopped_extent_words import WordRows, STRENGTH
from src.statistics.factored_word_rows import compile_stock
from src.statistics.stopped_word_stock import forward_normalizer, word_log_probability


def log_sum(values):
    peak = max(values, default=-np.inf)
    return peak + log(fsum(exp(value-peak) for value in values)) if isfinite(peak) else -np.inf


def row_log_sum(values):
    peaks = np.max(values, axis=1)
    result = np.full(len(peaks), -np.inf)
    finite = np.isfinite(peaks)
    result[finite] = peaks[finite] + np.log(
        np.exp(values[finite]-peaks[finite, None]).sum(axis=1))
    return result


class AuditWordRows(WordRows):
    """Independently update complete context Counters after the observed word."""

    def __init__(self, prior):
        super().__init__(prior, True)
        self.context_counts = defaultdict(Counter)

    def observe_word(self, word):
        a, b = self.a, self.b
        changed = set()
        for char in word + " ":
            c = self.law.index[char]
            self.context_counts[a, b][c] += 1
            changed.add((a, b))
            a, b = b, c
        for first, second in sorted(changed):
            counter = self.context_counts[first, second]
            counts = np.array([counter.get(c, 0) for c in range(self.law.start)])
            self.counts[first, second] = counts
            self.p[first, second] = (
                STRENGTH*self.law.p[first, second]+counts)/(STRENGTH+sum(counter.values()))
        self.a, self.b = a, b


class WordKernel:
    """One immutable-before-observation snapshot and its two vocabulary classes."""

    def __init__(self, rows, compiled, width, audit=False):
        assert 1 <= width <= 512
        self.rows, self.width, self.group = rows, width, compiled.get(width)
        self.harmonics, scales = rows.harmonics(width)
        self.normalizer = (forward_normalizer(rows, width) if audit else
            log(fsum(rows.p[rows.a, rows.b, :rows.glyphs] *
                     self.harmonics[width-1][rows.b, :rows.glyphs]))+scales[width-1])
        self.exclusion = None
        self.known_logs = np.array([])
        if self.group is None:
            self.log_known, self.log_unknown = -np.inf, 0.
            return
        self.known_logs = self.trie_log_weights() if audit else self.path_log_weights()
        self.log_known = log_sum(self.known_logs)-self.normalizer
        assert self.log_known <= 1e-9
        if len(self.group["words"]) == rows.glyphs**width:
            assert abs(self.log_known) < 1e-9
            self.log_known, self.log_unknown = 0., -np.inf
        elif self.log_known >= -1e-8:
            # Nonnegative complement recursion handles cancellation near full stock.
            self.prepare_exclusion()
        else:
            self.log_unknown = log(-expm1(self.log_known))
        assert abs(float(np.logaddexp(self.log_known, self.log_unknown))) < 1e-9

    def path_log_weights(self):
        rows, group = self.rows, self.group
        logs = np.log(rows.p[rows.a, rows.b, group["heads"]])
        if self.width == 1:
            return logs + np.log(rows.p[rows.b, group["heads"], rows.space])
        return (logs + np.log(rows.p[rows.b, group["heads"], group["seconds"]]) +
                np.log(rows.p.ravel()[group["tails"]]).sum(axis=1))

    def trie_log_weights(self):
        rows = self.rows
        probabilities = np.zeros(1)
        for size, level in enumerate(self.group["trie_levels"], 1):
            a = rows.a if size == 1 else rows.b if size == 2 else level["a"]
            b = rows.b if size == 1 else level["b"]
            probabilities = probabilities[level["parent"]] + np.log(rows.p[a, b, level["c"]])
        last = self.group["trie_levels"][-1]
        a = rows.b if self.width == 1 else last["b"]
        return probabilities + np.log(rows.p[a, last["c"], rows.space])

    def prepare_exclusion(self):
        if self.exclusion is not None:
            return
        rows = self.rows
        levels = self.group["trie_levels"]
        known = np.zeros(len(levels[-1]["c"]))
        unknown = np.full(len(known), -np.inf)
        exclusion = [None]*self.width
        for depth in reversed(range(self.width)):
            count = 1 if depth == 0 else len(levels[depth-1]["c"])
            if depth == 0:
                a, b = rows.a, rows.b
            else:
                previous = levels[depth-1]
                a = rows.b if depth == 1 else previous["b"]
                b = previous["c"]
            remaining = self.width-depth
            weights = np.broadcast_to(
                rows.p[a, b, :rows.glyphs] *
                self.harmonics[remaining-1][b, :rows.glyphs], (count, rows.glyphs)).copy()
            probabilities = weights/weights.sum(axis=1, keepdims=True)
            log_probabilities = np.log(probabilities)
            child = np.full((count, rows.glyphs), -1, dtype=np.intp)
            edge = levels[depth]
            child[edge["parent"], edge["c"]] = np.arange(len(edge["c"]))
            known_child = np.full_like(probabilities, -np.inf)
            unknown_child = np.zeros_like(probabilities)
            known_child[edge["parent"], edge["c"]] = known
            unknown_child[edge["parent"], edge["c"]] = unknown
            known = row_log_sum(log_probabilities+known_child)
            unknown_weights = log_probabilities+unknown_child
            unknown = row_log_sum(unknown_weights)
            exclusion[depth] = child, unknown_weights
        assert len(known) == len(unknown) == 1
        assert abs(float(np.logaddexp(known[0], unknown[0]))) < 1e-9
        self.log_known, self.log_unknown = float(known[0]), float(unknown[0])
        self.exclusion = exclusion

    def adjusted(self, offset):
        assert isfinite(offset)
        normalizer = float(np.logaddexp(self.log_known, self.log_unknown+offset))
        probability = exp(self.log_unknown+offset-normalizer)
        return probability, normalizer

    def log_probability(self, word, stock, offset):
        assert len(word) == self.width
        _, normalizer = self.adjusted(offset)
        return (word_log_probability(self.rows, word, self.normalizer) +
                offset*(word not in stock)-normalizer)

    def base_draw(self, rng, prefix=""):
        rows = self.rows
        a, b = rows.a, rows.b
        for char in prefix:
            a, b = b, rows.law.index[char]
        word = list(prefix)
        for remaining in range(self.width-len(prefix), 0, -1):
            weights = rows.distribution(a, b, remaining, self.harmonics)
            c = rng.choices(rows.letters, weights=weights, k=1)[0]
            word.append(rows.law.alphabet[c])
            a, b = b, c
        return "".join(word)

    def exclusion_draw(self, rng):
        self.prepare_exclusion()
        assert isfinite(self.log_unknown)
        node = 0
        word = []
        for child, log_weights in self.exclusion:
            values = log_weights[node]
            peak = float(values.max())
            assert isfinite(peak)
            c = rng.choices(self.rows.letters, weights=np.exp(values-peak), k=1)[0]
            word.append(self.rows.law.alphabet[c])
            node = int(child[node, c])
            if node < 0:
                return self.base_draw(rng, "".join(word))
        raise AssertionError("An excluded stock word reached an unfamiliar terminal")

    def draw(self, offset, stock, rng, rejection_attempts=128):
        assert 0 <= rejection_attempts <= 128
        unfamiliar, _ = self.adjusted(offset)
        if rng.random() >= unfamiliar:
            assert self.group is not None and len(self.known_logs)
            weights = np.exp(self.known_logs-float(self.known_logs.max()))
            word = rng.choices(self.group["words"], weights=weights, k=1)[0]
            assert word in stock
            return word, 0, False
        if self.group is None:
            return self.base_draw(rng), 1, False
        for attempt in range(1, rejection_attempts+1):
            word = self.base_draw(rng)
            if word not in stock:
                return word, attempt, False
        # Switching between exact conditional samplers leaves their law identical.
        word = self.exclusion_draw(rng)
        assert word not in stock
        return word, rejection_attempts, True


def fit_offset(events):
    """Fit one unpenalized intercept to (log K, log U, label, positive weight)."""
    assert events and all(weight > 0 and label in (False, True) for _,_,label,weight in events)
    informative = [row for row in events if isfinite(row[0]) and isfinite(row[1])]
    for known, unknown, label, _ in events:
        assert abs(float(np.logaddexp(known, unknown))) < 1e-9
        assert isfinite(known) or label
        assert isfinite(unknown) or not label
    if {row[2] for row in informative} != {False, True}:
        return dict(status="UNIDENTIFIED_FINITE_OFFSET", offset=None, informative=len(informative))

    def gradient(offset):
        terms = []
        for known, unknown, label, weight in events:
            normalizer = float(np.logaddexp(known, unknown+offset))
            probability = exp(unknown+offset-normalizer)
            terms.append(weight*(label-probability))
        return fsum(terms)

    lower, upper = -1., 1.
    for _ in range(20):
        if gradient(lower) > 0 and gradient(upper) < 0:
            break
        lower *= 2
        upper *= 2
    else:
        return dict(status="UNBRACKETED_FINITE_OFFSET", offset=None, informative=len(informative))
    for _ in range(80):
        middle = (lower+upper)/2
        if gradient(middle) > 0:
            lower = middle
        else:
            upper = middle
    offset = (lower+upper)/2
    return dict(status="FINITE_OFFSET", offset=offset, informative=len(informative),
                gradient=gradient(offset), bracket=[lower,upper],
                weighted_events=fsum(row[3] for row in events))
