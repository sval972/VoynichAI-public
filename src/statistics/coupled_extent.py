"""Joint and within-width vocabulary corrections for complete finite-N records."""
from math import expm1, fsum, isfinite, log

import numpy as np

from src.statistics import endogenous_width_words as original
from src.statistics import vocabulary_tilt as fixed
from src.statistics.stopped_extent_words import MAX_EXTENT, WordRows


MODELS = ("JOINT", "CONDITIONAL_ENDO", "CONDITIONAL_RENEWAL")


class WordSnapshot:
    """One immutable probability snapshot with shared backward harmonics."""

    def __init__(self, rows, remaining, audit=False):
        assert 1 <= remaining <= MAX_EXTENT
        self.law = rows.law
        self.p = rows.p.copy()
        self.a, self.b = rows.a, rows.b
        self.glyphs, self.space, self.letters = rows.glyphs, rows.space, rows.letters
        self.audit = audit
        self.maximum = remaining
        initial_width = 1 if audit else remaining
        self.values, self.scales = WordRows.harmonics(self, initial_width)
        if audit:
            self.log_masses = original.length_logs(self, remaining, True)
        else:
            initial = self.p[self.a, self.b, :self.glyphs]
            self.log_masses = [
                log(fsum(initial*self.values[length-1][self.b, :self.glyphs]))+
                self.scales[length-1] for length in range(1, remaining+1)]

    def harmonics(self, width):
        assert 1 <= width <= self.maximum
        while len(self.values) < width:
            assert self.audit
            current = (self.p[:, :, :self.glyphs]*
                       self.values[-1][None, :, :self.glyphs]).sum(axis=2)
            scale = float(current.max())
            assert scale > 0 and np.isfinite(scale)
            self.values.append(current/scale)
            self.scales.append(self.scales[-1]+log(scale))
        return self.values[:width], self.scales[:width]

    def distribution(self, first, second, remaining, harmonics=None):
        return WordRows.distribution(self, first, second, remaining, harmonics)


class WidthWordKernel(fixed.WordKernel):
    """Use the qualified class algebra with a shared, independently checked raw mass."""

    def __init__(self, snapshot, compiled, width, audit=False):
        self.rows = snapshot
        self.width = width
        self.group = compiled.get(width)
        self.harmonics, _ = snapshot.harmonics(width)
        self.normalizer = snapshot.log_masses[width-1]
        self.exclusion = None
        self.known_logs = np.array([])
        if self.group is None:
            self.log_known, self.log_unknown = -np.inf, 0.
            return
        self.known_logs = self.trie_log_weights() if audit else self.path_log_weights()
        self.log_known = fixed.log_sum(self.known_logs)-self.normalizer
        assert self.log_known <= 1e-9
        if len(self.group["words"]) == snapshot.glyphs**width:
            assert abs(self.log_known) < 1e-9
            self.log_known, self.log_unknown = 0., -np.inf
        elif self.log_known >= -1e-8:
            self.prepare_exclusion()
        else:
            self.log_unknown = log(-expm1(self.log_known))
        assert abs(float(np.logaddexp(self.log_known, self.log_unknown))) < 1e-9


class ExtentFamily:
    """Complete next-word laws at a supplied remaining literal extent."""

    def __init__(self, rows, stock, compiled, remaining, widths=None, audit=False):
        self.snapshot = WordSnapshot(rows, remaining, audit)
        self.stock = stock
        self.compiled = compiled
        self.remaining = remaining
        self.widths = widths
        self.audit = audit
        self.allowed = original.feasible(remaining)
        self.kernels = {}
        self.raw_logs = np.array([self.snapshot.log_masses[width-1] for width in self.allowed])
        known, unknown = [], []
        for width, raw in zip(self.allowed, self.raw_logs, strict=True):
            if width in compiled:
                kernel = self.kernel(width)
                known.append(raw+kernel.log_known)
                unknown.append(raw+kernel.log_unknown)
            else:
                known.append(-np.inf)
                unknown.append(raw)
        self.known_raw = np.array(known)
        self.unknown_raw = np.array(unknown)
        self.raw_normalizer = fixed.log_sum(self.raw_logs)
        self.log_known = fixed.log_sum(known)-self.raw_normalizer
        self.log_unknown = fixed.log_sum(unknown)-self.raw_normalizer
        assert abs(float(np.logaddexp(self.log_known, self.log_unknown))) < 1e-9

    def kernel(self, width):
        assert width in self.allowed
        if width not in self.kernels:
            self.kernels[width] = WidthWordKernel(
                self.snapshot, self.compiled, width, self.audit)
        return self.kernels[width]

    def width_log_weights(self, model, offset):
        assert model in MODELS and isfinite(offset)
        if model == "JOINT":
            return np.logaddexp(self.known_raw, self.unknown_raw+offset)
        if model == "CONDITIONAL_ENDO":
            return self.raw_logs
        assert self.widths is not None
        allowed, values = self.widths.weights(self.remaining, True)
        assert allowed == self.allowed and min(values) > 0
        return np.log(values)

    def width_probabilities(self, model, offset):
        values = self.width_log_weights(model, offset)
        normalizer = fixed.log_sum(values)
        probabilities = np.exp(values-normalizer)
        assert abs(fsum(probabilities)-1) < 1e-9
        return probabilities, normalizer

    def expected_unknown(self, model, offset):
        weights, _ = self.width_probabilities(model, offset)
        known = self.known_raw-self.raw_logs
        unknown = self.unknown_raw-self.raw_logs
        normalizers = np.logaddexp(known, unknown+offset)
        probabilities = np.exp(unknown+offset-normalizers)
        return fsum(weights*probabilities)

    def expected_width(self, model, offset):
        probabilities, _ = self.width_probabilities(model, offset)
        return fsum(probabilities*np.array(self.allowed))

    def log_probability(self, word, model, offset):
        width = len(word)
        assert width in self.allowed
        values = self.width_log_weights(model, offset)
        normalizer = fixed.log_sum(values)
        if model == "JOINT":
            raw = fixed.word_log_probability(self.snapshot, word, 0.)
            return raw+offset*(word not in self.stock)-normalizer
        position = self.allowed.index(width)
        return values[position]-normalizer+self.kernel(width).log_probability(
            word, self.stock, offset)

    def draw(self, model, offset, rng):
        values = self.width_log_weights(model, offset)
        peak = float(values.max())
        width = rng.choices(self.allowed, weights=np.exp(values-peak), k=1)[0]
        word, attempts, complement = self.kernel(width).draw(offset, self.stock, rng)
        assert len(word) == width and (width == self.remaining or width <= self.remaining-2)
        return dict(word=word, base_attempts=attempts,
                    positive_complement_fallback=complement)


def draw_conditional_renewal(rows, stock, compiled, remaining, widths, offset, rng, audit=False):
    """Factor the independent renewal width from its conditional spelling draw."""
    allowed, values = widths.weights(remaining, True)
    log_weights = np.log(values)
    probabilities = np.exp(log_weights-fixed.log_sum(log_weights))
    known_widths = [width for width in allowed if width in compiled]
    snapshot = WordSnapshot(rows, max(known_widths, default=1), audit)
    kernels = {width:WidthWordKernel(snapshot, compiled, width, audit) for width in known_widths}
    unknown = np.ones(len(allowed))
    for position, width in enumerate(allowed):
        if width in kernels:
            unknown[position] = kernels[width].adjusted(offset)[0]
    expected = fsum(probabilities*unknown)
    width = rng.choices(allowed, weights=np.exp(log_weights-float(log_weights.max())), k=1)[0]
    if width in kernels:
        kernel = kernels[width]
    else:
        selected = snapshot if width <= snapshot.maximum else WordSnapshot(rows, width, audit)
        kernel = WidthWordKernel(selected, compiled, width, audit)
    word, attempts, complement = kernel.draw(offset, stock, rng)
    return dict(word=word, base_attempts=attempts, positive_complement_fallback=complement,
                expected_unfamiliar=expected)
