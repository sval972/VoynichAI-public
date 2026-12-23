"""Partition unchanged unfamiliar-word laws by prior exact-cache membership."""
from math import exp, expm1, fsum, isfinite, log, log1p

import numpy as np

from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.factored_word_rows import compile_stock
from src.statistics.two_scale_reuse import log_mixture
from src.statistics.vocabulary_tilt import log_sum

FIELDS = ("TOTAL", "EVENT", "IDENTITY", "SEEN_IDENTITY", "NEW_IDENTITY", "EVENT_MINUS_IDENTITY")


def mixture_mass(values, weights):
    """An impossible event has zero mass under every active mixture channel."""
    return log_sum([log(weight)+value for value,weight in zip(values,weights,strict=True)
                    if weight > 0 and isfinite(value)])


def log_complement(value):
    assert value <= 0
    if value == -np.inf:
        return 0.
    if value == 0:
        return -np.inf
    return log1p(-exp(value)) if value < -log(2) else log(-expm1(value))


def positive_edit_complement(kernel, pool):
    """Sum eligible outside edges directly when subtraction would lose precision."""
    terms = []
    for parent_index, parent in enumerate(kernel.parents):
        for position, original in enumerate(parent):
            for code, char in enumerate(kernel.index.letters):
                if char != original and not kernel.known[parent_index, position, code]:
                    candidate = parent[:position]+char+parent[position+1:]
                    if candidate not in pool:
                        terms.append(kernel.counts[parent_index]*kernel.replacements[parent_index, position, code])
    numerator = fsum(terms)
    return log(numerator/kernel.edit_totals[1]) if numerator else -np.inf


def partition(kernel, audit=False):
    """Return three channel log masses for seen/new, before target characters."""
    fresh = kernel.fresh
    assert isfinite(fresh.log_unknown)
    pool = frozenset(kernel.exact[1])
    if not pool:
        return pool, np.full(3, -np.inf), np.zeros(3), dict(empty=True, full=False, fresh_positive=False, edit_positive=False)
    stock_count = len(fresh.group["words"]) if fresh.group else 0
    if len(pool) == fresh.rows.glyphs**fresh.width-stock_count:
        return pool, np.zeros(3), np.full(3, -np.inf), dict(empty=False, full=True, fresh_positive=False, edit_positive=False)
    _, normalizer = fresh.adjusted(0.)
    class_log = fresh.log_unknown-normalizer
    vectors = [kernel.component_logs(word, 0.) for word in sorted(pool)]
    inside = np.array([log_sum([row[column] for row in vectors])-class_log for column in range(3)])
    assert np.max(inside) < 1e-8 and abs(inside[2]) < 1e-8
    outside = np.zeros(3)
    fresh_positive = bool(inside[0] >= -1e-8)
    if fresh_positive:
        stock = set(fresh.group["words"] if fresh.group else ()) | set(pool)
        combined = FactoredVocabularyKernel(fresh.rows, compile_stock(stock, fresh.rows.law.alphabet), fresh.width, audit)
        outside[0] = combined.log_unknown-fresh.log_unknown
        assert outside[0] <= 0
        inside[0] = log_complement(outside[0])
    else:
        outside[0] = log_complement(inside[0])
    inside[2], outside[2] = 0., -np.inf
    edit_positive = bool(kernel.edit_totals[1] and inside[1] >= -1e-8)
    if not kernel.edit_totals[1]:
        inside[1], outside[1] = inside[0], outside[0]
    elif edit_positive:
        outside[1] = positive_edit_complement(kernel, pool)
        assert outside[1] <= 0
        inside[1] = log_complement(outside[1])
    else:
        outside[1] = log_complement(inside[1])
    assert np.max(abs(np.logaddexp(inside, outside))) < 1e-9
    return pool, inside, outside, dict(empty=False, full=False, fresh_positive=fresh_positive, edit_positive=edit_positive)


def score(kernel, word, weights, masses, offset=0.):
    """Use the common unfamiliar-word denominator for every signed contribution."""
    pool, inside, outside, _ = masses
    assert word not in kernel.stock and len(word) == kernel.fresh.width
    seen = word in pool
    event_logs = inside if seen else outside
    components = kernel.component_logs(word, offset)
    total = (log_mixture(components, weights)-components[0])/log(2)
    event = (mixture_mass(event_logs, weights)-event_logs[0])/log(2)
    identity = total-event
    assert all(isfinite(value) for value in (total, event, identity))
    return [total, event, identity, identity if seen else 0., identity if not seen else 0., event-identity]


def encoded(values):
    return [float(value) if isfinite(value) else None for value in values]
