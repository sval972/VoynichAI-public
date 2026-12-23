"""Independent end-of-word Counter updates for the qualified frozen word law."""
from collections import Counter, defaultdict

import numpy as np

from src.statistics.factored_word_rows import FactoredWordRows


class CounterWordRows(FactoredWordRows):
    def __init__(self, prior):
        super().__init__(prior, True)
        self.context_counts = defaultdict(Counter)

    def observe_word(self, word):
        a, b = self.a, self.b
        changed = set()
        for char in word + " ":
            c = self.law.index[char]
            self.context_counts[a, b][c] += 1
            changed.add((a, b))
            a, b = b, c
        for first, second in sorted(changed):
            counter = self.context_counts[first, second]
            values = np.array([counter.get(c, 0) for c in range(self.law.start)], dtype=np.int64)
            total = sum(counter.values())
            self.counts[first, second] = values
            self.page_totals[first, second] = total
            self.p[first, second] = (20*self.law.p[first, second] + values)/(20+total)
            for c, count in counter.items():
                self.page_triples[first, second, c] = count
        self.a, self.b = a, b
        self.snapshot = None
