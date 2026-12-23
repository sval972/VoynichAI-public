"""Same cell law: guarded complements, positive fallback and two contractions."""
from math import expm1, isfinite, log

import numpy as np

from src.statistics.hurdle_edge_cells import edge_exclusion_log_mass, hurdle_cell_log_mass
from src.statistics.stopped_word_stock import word_log_probability
from src.statistics.vocabulary_tilt import log_sum

SAFE_LOG_GAP = -1e-3


def bump(counters, key):
    if counters is not None:
        counters[key] = counters.get(key, 0)+1


def edge_total(rows, width, first, last, audit=False, counters=None):
    assert 1 <= width <= 512
    p, index = rows.p, rows.law.index
    f, z = index[first], index[last]
    if width == 1:
        return (log(p[rows.a, rows.b, f])+log(p[rows.b, f, rows.space])
                if first == last else -np.inf)
    logs = np.log(p)
    terminal = logs[:, :, z]+logs[:, z, rows.space][None, :]
    prefix = float(logs[rows.a, rows.b, f])
    if audit:
        state = np.full(p.shape[:2], -np.inf)
        state[rows.b, f] = prefix
        for _ in range(width-2):
            following = np.full_like(state, -np.inf)
            following[:, :rows.glyphs] = np.logaddexp.reduce(
                state[:, :, None]+logs[:, :, :rows.glyphs], axis=0)
            state = following
        return log_sum((state+terminal).ravel())
    scale = float(terminal.max())
    values = np.exp(terminal-scale)
    for _ in range(width-2):
        values = np.einsum('abc,bc->ab', p[:, :, :rows.glyphs], values[:, :rows.glyphs])
        maximum = float(values.max())
        if maximum <= 0 or not isfinite(maximum):
            bump(counters, 'scaled_underflow_fallback')
            return edge_exclusion_log_mass(rows, width, first, last, ())
        values /= maximum
        scale += log(maximum)
    selected = float(values[rows.b, f])
    if selected <= 0:
        bump(counters, 'scaled_underflow_fallback')
        return edge_exclusion_log_mass(rows, width, first, last, ())
    return prefix+log(selected)+scale


def raw_edge_complement(fresh, first, last, extra=(), audit=False, counters=None):
    """Exclude fitting stock and a disjoint finite qualified-unfamiliar pool."""
    total = edge_total(fresh.rows, fresh.width, first, last, audit, counters)
    if not isfinite(total):
        bump(counters, 'empty_edge')
        return total
    words = fresh.group['words'] if fresh.group else ()
    extras = {w for w in extra if len(w) == fresh.width and w[0] == first and w[-1] == last}
    assert not extras.intersection(words)
    known = [fresh.known_logs[i] for i, w in enumerate(words) if w[0] == first and w[-1] == last]
    known.extend(word_log_probability(fresh.rows, w, 0.) for w in sorted(extras))
    excluded = log_sum(known)
    if not isfinite(excluded):
        bump(counters, 'unexcluded_edge')
        return total
    difference = excluded-total
    assert difference <= 1e-8, 'Excluded raw mass exceeds full boundary mass'
    if difference < SAFE_LOG_GAP:
        bump(counters, 'separated_complement')
        return total+log(-expm1(difference))
    bump(counters, 'positive_complement_fallback')
    return edge_exclusion_log_mass(fresh.rows, fresh.width, first, last, set(words)|extras)


def fast_hurdle_cell_log_mass(law, word, audit=False, counters=None):
    fresh = law.kernel.fresh
    unknown = int(word not in law.kernel.stock)
    pool, _, _ = law.parts(unknown)
    if not unknown or word in pool:
        bump(counters, 'finite_cell')
        return hurdle_cell_log_mass(law, word)
    raw_word = word_log_probability(fresh.rows, word, fresh.normalizer)
    factor = law.log_probability(word)-raw_word
    raw = raw_edge_complement(fresh, word[0], word[-1], pool, audit, counters)-fresh.normalizer
    value = raw+factor
    assert isfinite(value) and value <= 1e-8
    return value
