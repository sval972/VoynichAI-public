"""Count spectra weighted by the number of equal adjacent tail words."""

import numpy as np


def paired_lengths(glyphs, start, cap):
    """Possible lengths for either of two equal words at this tail start."""
    for size in range(1, min(cap, (len(glyphs)-start)//2)+1):
        if glyphs[start:start+size] == glyphs[start+size:start+2*size]:
            yield size


def forward_moment(glyphs, weights, opening):
    n, cap, models = weights.shape
    mass = np.full((n+1, n+1, models), -np.inf)
    moment = np.full_like(mass, -np.inf)
    mass[1:len(opening)+1, 0] = opening[:, None]
    for start in range(1, n):
        ends = np.arange(start+1, min(start+cap, n)+1)
        edges = weights[start, :len(ends), None]
        mass[ends, 1:start+1] = np.logaddexp(mass[ends, 1:start+1], edges + mass[start, :start])
        moment[ends, 1:start+1] = np.logaddexp(moment[ends, 1:start+1], edges + moment[start, :start])
        for size in paired_lengths(glyphs, start, cap):
            middle, end = start+size, start+2*size
            edge_pair = weights[start, size-1] + weights[middle, size-1]
            moment[end, 2:start+2] = np.logaddexp(moment[end, 2:start+2], edge_pair + mass[start, :start])
    return mass[n, 2:].T, moment[n, 2:].T


def audit_pairs(glyphs, weights, opening):
    n, cap, models = weights.shape
    before = np.full((n+1, n+1, models), -np.inf)
    after = np.full_like(before, -np.inf)
    before[1:len(opening)+1, 0] = opening[:, None]
    after[n, 0] = 0.
    for end in range(2, n+1):
        starts = np.arange(max(1, end-cap), end)
        factors = weights[starts, end-starts-1, None]
        before[end, 1:end] = np.logaddexp.reduce(factors + before[starts, :end-1], axis=0)
    for start in range(n-1, 0, -1):
        ends = np.arange(start+1, min(start+cap, n)+1)
        factors = weights[start, :len(ends), None]
        after[start, 1:n-start+1] = np.logaddexp.reduce(factors + after[ends, :n-start], axis=0)
    total = np.full((n-1, models), -np.inf)
    # For each candidate pair, sum independent outside counts with the pair fixed.
    for start in range(1, n-1):
        for size in range(1, min(cap, (n-start)//2)+1):
            middle, end = start+size, start+2*size
            if any(glyphs[i] != glyphs[i+size] for i in range(start, middle)):
                continue
            pair_weight = weights[start, size-1] + weights[middle, size-1]
            for suffix_count, suffix_mass in enumerate(after[end, :n-end+1]):
                paths = before[start, :start] + pair_weight + suffix_mass
                target = total[suffix_count:suffix_count+start]
                np.logaddexp(target, paths, out=target)
    return before[n, 2:].T, total.T
