"""Use the qualified vocabulary algebra with factored forward EOS masses."""
from math import expm1, fsum, log

import numpy as np

from src.statistics import vocabulary_tilt as original


class FactoredVocabularyKernel(original.WordKernel):
    """Retain class and word laws while sharing exact sparse row contractions."""

    def __init__(self, rows, compiled, width, audit=False):
        assert 1 <= width <= 512
        self.rows, self.width, self.group = rows, width, compiled.get(width)
        self.harmonics, scales = rows.harmonics(width)
        self.normalizer = (rows.forward_normalizer(width) if audit else
            log(fsum(rows.p[rows.a, rows.b, :rows.glyphs]*
                     self.harmonics[width-1][rows.b, :rows.glyphs]))+scales[width-1])
        self.exclusion = None
        self.known_logs = np.array([])
        if self.group is None:
            self.log_known, self.log_unknown = -np.inf, 0.
            return
        self.known_logs = self.trie_log_weights() if audit else self.path_log_weights()
        self.log_known = original.log_sum(self.known_logs)-self.normalizer
        assert self.log_known <= 1e-9
        if len(self.group["words"]) == rows.glyphs**width:
            assert abs(self.log_known) < 1e-9
            self.log_known, self.log_unknown = 0., -np.inf
        elif self.log_known >= -1e-8:
            self.prepare_exclusion()
        else:
            self.log_unknown = log(-expm1(self.log_known))
        assert abs(float(np.logaddexp(self.log_known, self.log_unknown))) < 1e-9
