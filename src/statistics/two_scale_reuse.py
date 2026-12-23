"""Proper finite-extent records with causal whole-word and fragment reuse."""
from collections import Counter, deque
from functools import lru_cache
from math import exp, fsum, log, log2
import numpy as np

from tools import E2194_span as spans

ADDRESS_CAP = 512
STRENGTH = 20
EM_STEPS = 12
MODELS = ("ROW", "FRAGMENT", "WORD", "TWO_SCALE")
SUBSETS = {"ROW": (0,), "FRAGMENT": (0, 1), "WORD": (0, 2), "TWO_SCALE": (0, 1, 2)}
LN2 = log(2)


class PageRows:
    """Observe every emitted symbol while predicting normalized letter rows."""

    def __init__(self, law, audit=False):
        self.law = law
        self.audit = audit
        self.counts = np.zeros((law.start + 1, law.start + 1, law.start), dtype=np.int64)
        self.letters = tuple(i for i, char in enumerate(law.alphabet) if char != " ")
        self.reset_context()

    def reset_context(self):
        self.a = self.b = self.law.start

    def letter_row(self):
        if self.audit:
            weights = [STRENGTH * float(self.law.p[self.a, self.b, c])
                       + int(self.counts[self.a, self.b, c]) for c in self.letters]
            denominator = fsum(weights)
            return np.array([weight / denominator for weight in weights])
        weights = (STRENGTH * self.law.p[self.a, self.b, list(self.letters)]
                   + self.counts[self.a, self.b, list(self.letters)])
        return weights / weights.sum()

    def observe(self, char):
        c = self.law.index[char]
        self.counts[self.a, self.b, c] += 1
        self.a, self.b = self.b, c

    def word_path(self, word):
        probabilities = []
        for char in word:
            row = self.letter_row()
            probabilities.append(float(row[self.letters.index(self.law.index[char])]))
            self.observe(char)
        return probabilities


class Memory:
    """The same last-512-address budget supplies both reuse scales."""

    def __init__(self):
        self.addresses = deque(maxlen=ADDRESS_CAP)
        self.words = deque()
        self.total = 0

    def observe(self, word, separator):
        assert word and " " not in word
        start = self.total
        self.addresses.extend((char, i + 1 < len(word)) for i, char in enumerate(word))
        self.total += len(word)
        self.words.append((word, start, self.total))
        if separator:
            self.addresses.append((" ", False))
            self.total += 1
        cutoff = max(0, self.total - ADDRESS_CAP)
        while self.words and self.words[0][1] < cutoff:
            self.words.popleft()

    def pool(self):
        # Source word ends already block continuation before space removal.
        return [(char, valid) for char, valid in self.addresses if char != " "]

    def word_counts(self, length):
        return Counter(word for word, _, _ in self.words if len(word) == length)


class LengthLaw:
    """The common full-support width law is truncated only by remaining N."""

    def __init__(self, counts):
        self.counts = Counter(counts)
        assert all(type(k) is int and k >= 1 and v >= 0 for k, v in self.counts.items())

    @lru_cache(maxsize=1024)
    def options(self, remaining):
        assert type(remaining) is int and remaining >= 1
        allowed = tuple(range(1, remaining - 1)) + (remaining,)
        weights = tuple(self.counts[length] + 2.0 ** (-length) for length in allowed)
        return allowed, weights

    def log_probability(self, length, remaining):
        assert length == remaining or 1 <= length <= remaining - 2
        allowed, weights = self.options(remaining)
        count = self.counts[length]
        numerator = log(count + 2.0 ** (-length)) if count else -length * LN2
        return numerator - log(fsum(weights))

    def draw(self, remaining, rng):
        allowed, weights = self.options(remaining)
        return rng.choices(allowed, weights=weights, k=1)[0]


def word_components(word, probabilities, pool, counts, alphabet, parameters, audit=False, moments=False):
    """Three complete conditional-width laws share all deterministic updates."""
    fresh = fsum(log(probability) for probability in probabilities)
    copied, expected = spans.filter_line(
        word, probabilities, pool, alphabet, parameters["onset"],
        parameters["persistence"], False, audit, moments,
    )
    fragment = fsum(copied) * LN2
    total = sum(counts.values())
    whole = fresh if not total else log(counts[word] / total) if counts[word] else -np.inf
    return np.array((fresh, fragment, whole)), expected


def log_mixture(values, weights):
    terms = [log(weight) + float(value) for weight, value in zip(weights, values, strict=True)
             if weight > 0 and np.isfinite(value)]
    assert terms
    maximum = max(terms)
    return maximum + log(fsum(exp(term - maximum) for term in terms))


def record_cases(record, rows, memory):
    """Build observed causal cases without using a current word in its bank."""
    rows.reset_context()
    words = record["text"].split(" ")
    remaining = len(record["text"])
    cases = []
    for position, word in enumerate(words):
        separator = position + 1 < len(words)
        case = dict(word=word, remaining=remaining, pool=memory.pool(),
                    counts=memory.word_counts(len(word)), q=rows.word_path(word))
        cases.append(case)
        memory.observe(word, separator)
        if separator:
            rows.observe(" ")
        remaining -= len(word) + separator
    assert remaining == 0
    return cases


def fit_fragment(cases, alphabet, budget, audit=False):
    """Qualified coherent-span EM, with source-word barriers and letter rows."""
    onset, persistence = .125, .5
    trace = []
    for iteration in range(EM_STEPS + 1):
        totals = np.zeros(4)
        terms = []
        for index, case in enumerate(cases):
            bits, expected = spans.filter_line(
                case["word"], case["q"], case["pool"], alphabet,
                onset, persistence, False, audit, iteration < EM_STEPS,
            )
            terms.append(case["weight"] * fsum(bits) * LN2)
            totals += case["weight"] * expected
            if index % 32 == 0:
                budget()
        objective = fsum(terms) + log(onset) + log(1-onset) + log(persistence) + log(1-persistence)
        if trace:
            assert objective >= trace[-1]["objective"] - 1e-7
        trace.append(dict(iteration=iteration, onset=onset, persistence=persistence, objective=objective))
        if iteration < EM_STEPS:
            onset = (totals[0] + 1) / (totals[1] + 2)
            persistence = (totals[2] + 1) / (totals[3] + 2)
        budget()
    return dict(onset=onset, persistence=persistence, trace=trace)


def fit_weights(cases, components, model):
    subset = SUBSETS[model]
    if len(subset) == 1:
        return dict(weights=[1., 0., 0.], trace=[])
    weights = np.full(len(subset), 1 / len(subset))
    trace = []
    for iteration in range(EM_STEPS + 1):
        totals = np.zeros(len(subset))
        terms = []
        for case, vector in zip(cases, components, strict=True):
            selected = vector[list(subset)]
            value = log_mixture(selected, weights)
            responsibility = np.exp(np.log(weights) + selected - value)
            totals += case["weight"] * responsibility
            terms.append(case["weight"] * value)
        objective = fsum(terms) + fsum(log(weight) for weight in weights)
        if trace:
            assert objective >= trace[-1]["objective"] - 1e-7
        trace.append(dict(iteration=iteration, weights=weights.tolist(), objective=objective))
        if iteration < EM_STEPS:
            weights = (totals + 1) / (totals.sum() + len(subset))
    full = [0., 0., 0.]
    for index, value in zip(subset, weights, strict=True):
        full[index] = float(value)
    return dict(weights=full, trace=trace)


def score_record(record, rows, memory, lengths, parameters, weights, audit=False):
    cases = record_cases(record, rows, memory)
    scores = []
    for case in cases:
        components, _ = word_components(
            case["word"], case["q"], case["pool"], case["counts"],
            rows.law.alphabet, parameters, audit,
        )
        length = lengths.log_probability(len(case["word"]), case["remaining"])
        scores.append(length + log_mixture(components, weights))
    return scores


def draw_record(extent, rows, memory, lengths, parameters, weights, rng):
    """Generate a finite record with every word width and initial letter paid."""
    rows.reset_context()
    remaining = extent
    words = []
    while remaining:
        length = lengths.draw(remaining, rng)
        component = rng.choices(range(3), weights=weights, k=1)[0]
        counts = memory.word_counts(length)
        pool = memory.pool()
        address = None
        if component == 2 and counts:
            choices = sorted(counts)
            word = rng.choices(choices, weights=[counts[w] for w in choices], k=1)[0]
            rows.word_path(word)
        else:
            letters = []
            for _ in range(length):
                if component == 1 and address is None and pool and rng.random() < parameters["onset"]:
                    address = rng.randrange(len(pool))
                if address is None:
                    letter = rng.choices(rows.letters, weights=rows.letter_row(), k=1)[0]
                    char = rows.law.alphabet[letter]
                else:
                    char, valid = pool[address]
                    address = address + 1 if valid and rng.random() < parameters["persistence"] else None
                letters.append(char)
                rows.observe(char)
            word = "".join(letters)
        separator = length < remaining
        memory.observe(word, separator)
        words.append(word)
        if separator:
            rows.observe(" ")
        remaining -= length + separator
    text = " ".join(words)
    assert len(text) == extent and not text.startswith(" ") and not text.endswith(" ") and "  " not in text
    return text
