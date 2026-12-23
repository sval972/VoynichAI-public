"""Normalized causal sign-span filters with explicit episode boundaries."""
from collections import Counter, defaultdict
from math import fsum, log, log2
from random import Random

import numpy as np

ADDRESS_CAP = 512
EM_STEPS = 12
SPACE = " "


def make_pool(lines):
    """Keep the last original sign addresses without joining source lines."""
    addresses = [(c, j + 1 < len(line)) for line in lines for j, c in enumerate(line)]
    return addresses[-ADDRESS_CAP:]


def pool_arrays(pool, alphabet, bounded):
    index = {c: i for i, c in enumerate(alphabet)}
    letters = np.array([index[c] for c, _ in pool], dtype=np.intp)
    valid = np.array([v for _, v in pool], dtype=bool)
    if len(valid):
        valid[-1] = False
    if bounded and len(valid) > 1:
        valid[:-1] &= (letters[:-1] != index[SPACE]) & (letters[1:] != index[SPACE])
    return letters, valid


class SignLaw:
    """A categorical sign law with two literal previous symbols and no EOS oracle."""

    def __init__(self, lines, alphabet, audit=False):
        self.alphabet = tuple(alphabet)
        self.index = {c: i for i, c in enumerate(alphabet)}
        self.start = len(alphabet)
        n = self.start
        mono = np.zeros((n + 1, n), dtype=np.int64)
        tri = np.zeros((n + 1, n + 1, n), dtype=np.int64)
        total = np.zeros(n, dtype=np.int64)
        for line in lines:
            tape = [n, n] + [self.index[c] for c in line]
            if audit:
                for j in range(2, len(tape)):
                    a, b, c = tape[j - 2:j + 1]
                    mono[b, c] += 1
                    tri[a, b, c] += 1
                    total[c] += 1
            else:
                a, b, c = np.array(tape[:-2]), np.array(tape[1:-1]), np.array(tape[2:])
                np.add.at(mono, (b, c), 1)
                np.add.at(tri, (a, b, c), 1)
                np.add.at(total, c, 1)
        background = (total + 1) / (total.sum() + n)
        first = (mono + 20 * background) / (mono.sum(axis=1, keepdims=True) + 20)
        self.p = (tri + 20 * first[None, :, :]) / (tri.sum(axis=2, keepdims=True) + 20)
        assert self.p.min() > 0 and np.max(np.abs(self.p.sum(axis=2) - 1)) < 1e-12
        self.count = int(total.sum())

    def path(self, text):
        tape = [self.start, self.start] + [self.index[c] for c in text]
        return np.array([self.p[a, b, c] for a, b, c in zip(tape, tape[1:], tape[2:])])


def filter_line(text, probabilities, pool, alphabet, onset, persistence, bounded, audit=False, moments=False):
    """Return every normalized prefix increment and optional exact EM counts."""
    assert len(text) == len(probabilities) and text
    assert 0 < onset < 1 and 0 < persistence < 1
    letters, valid = pool_arrays(pool, alphabet, bounded)
    m = len(letters)
    if not m:
        return np.log2(probabilities), np.zeros(4)
    index = {c: i for i, c in enumerate(alphabet)}
    masks = {c: letters == index[c] for c in set(text)}
    free = 1.
    active = np.zeros(m)
    steps = []
    increments = []
    for c, q in zip(text, probabilities, strict=True):
        mask = masks[c]
        copying = (active + free * onset / m) * mask
        fresh = free * (1 - onset) * q
        following = np.zeros(m)
        if audit:
            np.add.at(following, np.flatnonzero(valid) + 1, copying[valid] * persistence)
            stopped = fsum(copying[~valid]) + (1 - persistence) * fsum(copying[valid])
            scale = fresh + stopped + fsum(following)
        else:
            following[1:] = copying[:-1] * valid[:-1] * persistence
            stopped = float(np.dot(copying, 1 - persistence * valid))
            scale = fresh + stopped + float(following.sum())
        assert scale > 0 and np.isfinite(scale)
        if moments:
            steps.append((free, active, mask, float(q), scale))
        increments.append(log2(scale))
        free, active = (fresh + stopped) / scale, following / scale
        assert abs(free + float(active.sum()) - 1) < 1e-11
    if not moments:
        return np.array(increments), np.zeros(4)
    backward_free = 1.
    backward_active = np.ones(m)
    expected = np.zeros(4)
    for free, active, mask, q, scale in reversed(steps):
        after = np.full(m, backward_free)
        after[valid] = ((1 - persistence) * backward_free
                        + persistence * backward_active[np.flatnonzero(valid) + 1])
        starts = free * onset / m
        copying = (active + starts) * mask
        fresh_count = free * (1 - onset) * q * backward_free / scale
        start_count = starts * float(np.dot(mask, after)) / scale
        continuation = (persistence * float(np.dot(copying[valid],
                            backward_active[np.flatnonzero(valid) + 1])) / scale)
        stopped = (1 - persistence) * float(copying[valid].sum()) * backward_free / scale
        expected += (start_count, start_count + fresh_count, continuation, continuation + stopped)
        previous_free = ((1 - onset) * q * backward_free + onset / m * float(np.dot(mask, after))) / scale
        previous_active = mask * after / scale
        backward_free, backward_active = previous_free, previous_active
    assert abs(backward_free - 1) < 1e-9 and np.min(expected) >= -1e-12
    assert expected[0] <= expected[1] + 1e-9 and expected[2] <= expected[3] + 1e-9
    return np.array(increments), expected


def fit_episodes(cases, law, bounded, audit, budget):
    """Twelve equal-group EM updates with fixed Beta(2,2) MAP priors."""
    size = Counter()
    for case in cases:
        size[case["group"]] += len(case["text"])
    assert len(size) >= 6 and sum(size.values()) >= 300
    weighted = [(case, law.path(case["text"]), 1000 / size[case["group"]]) for case in cases]
    onset, persistence = .125, .5
    history = []
    for iteration in range(EM_STEPS + 1):
        terms = []
        totals = np.zeros(4)
        for j, (case, q, weight) in enumerate(weighted):
            bits, counts = filter_line(case["text"], q, case["pool"], law.alphabet,
                                       onset, persistence, bounded, audit, moments=iteration < EM_STEPS)
            terms.append(weight * fsum(bits) * log(2))
            totals += weight * counts
            if j % 16 == 0:
                budget()
        objective = fsum(terms) + log(onset) + log(1 - onset) + log(persistence) + log(1 - persistence)
        if history:
            assert objective >= history[-1]["objective"] - 1e-7
        history.append(dict(iteration=iteration, onset=onset, persistence=persistence, objective=objective))
        if iteration < EM_STEPS:
            onset = (totals[0] + 1) / (totals[1] + 2)
            persistence = (totals[2] + 1) / (totals[3] + 2)
        budget()
    return dict(onset=onset, persistence=persistence, trace=history,
                group_symbols=dict(size), steps=EM_STEPS, prior="Beta(2,2) each")


def draw_line(length, pool, law, onset, persistence, bounded, rng):
    letters, valid = pool_arrays(pool, law.alphabet, bounded)
    m = len(letters)
    address = None
    a = b = law.start
    emitted = []
    for _ in range(length):
        if address is None and m and rng.random() < onset:
            address = rng.randrange(m)
        if address is None:
            pick = rng.choices(range(len(law.alphabet)), weights=law.p[a, b], k=1)[0]
        else:
            pick = int(letters[address])
            address = address + 1 if valid[address] and rng.random() < persistence else None
        emitted.append(law.alphabet[pick])
        a, b = b, pick
    return "".join(emitted)
