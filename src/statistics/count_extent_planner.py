"""Positive word-width planning conditional on remaining letters and count.

The current profile is frozen only for this decision's lookahead. Recomputing it
after the emitted word defines a sequential law, not global conditioning of an
adaptive unconstrained spelling process. Log probabilities retain rare support.
"""
from functools import lru_cache
from math import comb, fsum, log

import numpy as np


@lru_cache(maxsize=64)
def _indices(extent, maximum):
    totals = np.arange(extent + 1)[:, None]
    widths = np.arange(1, maximum + 1)[None, :]
    indices = totals - widths
    return np.maximum(indices, 0), indices >= 0


def _logsum(values):
    peak = max(values)
    if not np.isfinite(peak):
        return -np.inf
    return peak + log(fsum(float(np.exp(x - peak)) for x in values))


def width_logs(profile_logs, count, letters, audit=False):
    """Return normalized log probabilities for widths 1..letters-count+1."""
    assert isinstance(count, int) and isinstance(letters, int)
    assert 1 <= count <= letters <= 512
    maximum = letters - count + 1
    assert len(profile_logs) >= maximum
    z = np.asarray(profile_logs[:maximum], dtype=float)
    assert np.all(np.isfinite(z))
    if count == 1:
        out = np.full(maximum, -np.inf)
        out[-1] = 0.
        return out
    # Remove an affine log tilt before convolution. This is an exact invariance
    # for every composition with the fixed total and count, not a fitted rate.
    slope = (z[-1] - z[0]) / max(1, maximum - 1)
    z = z - z[0] - slope * np.arange(maximum)
    if audit:
        previous = [0.] + [-np.inf] * (letters - 1)
        for k in range(1, count):
            current = [-np.inf] * letters
            for total in range(k, min(letters, k * maximum + 1)):
                terms = [float(z[w-1]) + previous[total-w]
                         for w in range(1, min(maximum, total-k+1)+1)]
                current[total] = _logsum(terms)
            previous = current
        values = [float(z[w-1]) + previous[letters-w] for w in range(1, maximum+1)]
        return np.array(values) - _logsum(values)
    previous = np.full(letters, -np.inf)
    previous[0] = 0.
    indices, valid = _indices(letters-1, maximum)
    for _ in range(1, count):
        terms = np.where(valid, previous[indices] + z[None, :], -np.inf)
        previous = np.logaddexp.reduce(terms, axis=1)
    values = z + previous[letters - np.arange(1, maximum+1)]
    return values - np.logaddexp.reduce(values)


def uniform_logs(count, letters):
    assert 1 <= count <= letters <= 512
    maximum = letters-count+1
    if count == 1:
        out = np.full(maximum, -np.inf)
        out[-1] = 0.
        return out
    denominator = log(comb(letters-1, count-1))
    return np.array([log(comb(letters-w-1, count-2))-denominator for w in range(1, maximum+1)])


def draw_width(log_probabilities, rng):
    peak = float(max(log_probabilities))
    weights = np.exp(np.asarray(log_probabilities)-peak)
    return rng.choices(range(1, len(weights)+1), weights=weights, k=1)[0]
