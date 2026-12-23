"""Let stopped spelling mass supply each feasible word width."""
from math import fsum, log
import numpy as np
from src.statistics.stopped_extent_words import WordRows, MAX_EXTENT


def feasible(remaining):
    assert 1 <= remaining <= MAX_EXTENT
    return tuple(range(1, remaining-1))+(remaining,)


def length_logs(rows, remaining, audit=False):
    """Compute exact finite stopped-word masses from a frozen snapshot."""
    assert 1 <= remaining <= MAX_EXTENT
    a, b = rows.a, rows.b
    if audit:
        state = np.zeros(rows.p.shape[:2])
        state[a, b] = 1.
        logs = []
        scale_log = 0.
        for _ in range(remaining):
            state = np.einsum("ab,abc->bc", state, rows.p[:, :, :rows.glyphs])
            padded = np.zeros(rows.p.shape[:2])
            padded[:, :rows.glyphs] = state
            scale = float(padded.max())
            assert scale > 0
            state = padded/scale
            scale_log += log(scale)
            mass = fsum((state*rows.p[:, :, rows.space]).ravel())
            assert mass > 0
            logs.append(log(mass)+scale_log)
        return logs
    harmonics, scales = rows.harmonics(remaining)
    initial = rows.p[a, b, :rows.glyphs]
    return [log(fsum(initial*harmonics[length-1][b, :rows.glyphs]))+scales[length-1]
            for length in range(1, remaining+1)]


def width_probabilities(rows, remaining, audit=False):
    logs = length_logs(rows, remaining, audit)
    allowed = feasible(remaining)
    maximum = max(logs[length-1] for length in allowed)
    weights = [float(np.exp(logs[length-1]-maximum)) for length in allowed]
    normalizer = fsum(weights)
    return allowed, [value/normalizer for value in weights], logs


def width_log_probability(rows, length, remaining, audit=False):
    allowed, _, logs = width_probabilities(rows, remaining, audit)
    assert length in allowed
    peak = max(logs[value-1] for value in allowed)
    normalizer = peak+log(fsum(float(np.exp(logs[value-1]-peak)) for value in allowed))
    return logs[length-1]-normalizer, logs[length-1]


def draw_word(rows, remaining, rng, audit=False):
    allowed, probabilities, _ = width_probabilities(rows, remaining, audit)
    length = rng.choices(allowed, weights=probabilities, k=1)[0]
    return rows.draw_word(length, True, rng)
