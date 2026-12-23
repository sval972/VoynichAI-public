"""Exact finite sums for the length distribution of the pooled word model."""

import numpy as np


def word_lengths(full, hazard, cap, audit):
    """Probability of length and final glyph given the previous final glyph."""
    g = full.shape[2]
    assert full.shape == hazard.shape == (g+1, g+1, g)
    assert not np.any(full[g, g]) and np.all((hazard >= 0) & (hazard <= 1))
    np.testing.assert_allclose(full.sum(axis=2)[:g], 1., atol=1e-14, rtol=0)
    np.testing.assert_allclose(full[g, :g].sum(axis=1), 1., atol=1e-14, rtol=0)
    kernel = np.zeros((cap+1, g, g))
    first = full[:g, g, :]
    kernel[1] = first * (hazard[:g, g, :] if cap > 1 else 1.)
    if cap > 1:
        second = full[g, :g, :]
        mass = (first - kernel[1])[:, :, None] * second[None, :, :]
        stopped = mass * (1. if cap == 2 else hazard[g, :g, :])
        kernel[2] = stopped.sum(axis=1)
        remaining = mass - stopped
        interior = full[:g, :g, :]
        ending = interior * hazard[:g, :g, :]
        continuing = interior * (1. - hazard[:g, :g, :])
        for age in range(3, cap+1):
            terminal = ending if age < cap else interior
            if audit:
                stopped = np.stack([remaining[:, :, right] @ terminal[:, right, :]
                                    for right in range(g)], axis=1)
                remaining = np.stack([remaining[:, :, right] @ continuing[:, right, :]
                                      for right in range(g)], axis=1)
            else:
                stopped = np.einsum('fpr,prc->frc', remaining, terminal)
                remaining = np.einsum('fpr,prc->frc', remaining, continuing)
            kernel[age] = stopped.sum(axis=1)
    np.testing.assert_allclose(kernel.sum(axis=(0, 2)), 1., atol=1e-12, rtol=0)
    return kernel


def line_length_spectra(kernel, maximum, audit):
    """Log probabilities of grouped line length by the number of tail words."""
    cap, g = len(kernel)-1, kernel.shape[1]
    opening = kernel.mean(axis=1)
    masses = np.zeros((maximum+1, maximum))
    if audit:
        state = np.zeros((maximum+1, g))
        state[0] = 1.
        for count in range(1, maximum):
            nxt = np.zeros_like(state)
            for length in range(1, min(cap, maximum-count+1)+1):
                nxt[count-1+length:] += state[count-1:maximum+1-length] @ kernel[length].T
            state = nxt
            for length in range(1, min(cap, maximum-count)+1):
                masses[count+length:, count] += state[count:maximum+1-length] @ opening[length]
    else:
        state = np.zeros((maximum+1, g))
        width = min(cap, maximum)
        state[:width+1] = opening[:width+1]
        for count in range(1, maximum):
            nxt = np.zeros_like(state)
            for length in range(1, min(cap, maximum-count)+1):
                nxt[count+length:] += state[count:maximum+1-length] @ kernel[length]
            state = nxt
            masses[:, count] = state.sum(axis=1)
    lengths = np.arange(maximum+1)[:, None]
    counts = np.arange(2, maximum)[None, :]
    compatible = (lengths >= counts+1) & (lengths <= cap*(counts+1))
    tested = masses[:, 2:]
    assert np.all(np.isfinite(tested)) and np.array_equal(tested > 0., compatible), 'Length support or underflow'
    assert np.all(tested.sum(axis=0) <= 1. + 1e-12)
    with np.errstate(divide='ignore'):
        return np.log(tested)
