"""Matched cross-group donor laws for remote word assignment."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from math import log2

from src.statistics.scaffold_reuse import decorations, interior, marks, position


PRIOR_WORDS = 8
LAWS = ('BASE', 'EXACT', 'TRANSFER')


def remote(a, b):
    """Exclude identical, one-edit and same-core pairs."""
    if a == b or interior(a) == interior(b):
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) > 1
    if len(a) > len(b):
        a, b = b, a
    if len(b) > len(a) + 1:
        return True
    cut = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), len(a))
    return a[cut:] != b[cut+1:]


@dataclass(frozen=True)
class Site:
    source_index: int
    page: str
    group: str
    target_index: int
    anchor: str
    target: str
    anchor_scaffold: tuple
    cell: tuple

    @property
    def target_id(self):
        return self.source_index, self.target_index


def sites(row, words, key):
    scaffolds = tuple(key(w) for w in words)
    for j in range(2, len(words)):
        for i in range(j-1):
            if scaffolds[i] is None or scaffolds[j] is None:
                continue
            cell = (j-i, position(i, len(words)), position(j, len(words)),
                    marks(words[j-1])[1], scaffolds[j])
            yield Site(row['source_index'], row['page'], row['group'], j, words[i], words[j], scaffolds[i], cell)


class Donors:
    def __init__(self, rows):
        self.counts = defaultdict(lambda: defaultdict(Counter))
        self.background = defaultdict(Counter)
        self.cache = {}
        for site in rows:
            self.background[site.cell][site.target] += 1
            if remote(site.anchor, site.target):
                self.counts[site.anchor, site.cell][site.group][site.target] += 1

    def pools(self, anchor, cell):
        if (anchor, cell) in self.cache:
            return self.cache[anchor, cell]
        exact = self.counts.get((anchor, cell), {})
        other = [self.counts.get((word, cell), {}) for word in decorations(anchor) if word != anchor]
        pools = []
        for group, pool in exact.items():
            alternate = sum((d.get(group, Counter()) for d in other), Counter())
            matched = min(pool.total(), alternate.total())
            if matched:
                pools.append((matched, pool, alternate))
        self.cache[anchor, cell] = pools
        return pools

    def matched(self, anchor, cell, candidates, audit=False):
        pools = self.pools(anchor, cell)
        mass = {law: [Fraction(0)] * len(candidates) for law in LAWS[1:]}
        total = sum(n for n, _, _ in pools)
        for matched, pool, alternate in pools:
            for law, data in (('EXACT', pool), ('TRANSFER', alternate)):
                denominator = data.total()
                if audit:
                    for i, word in enumerate(candidates):
                        mass[law][i] += sum((Fraction(matched, denominator) for _ in range(data[word])), Fraction(0))
                else:
                    for i, word in enumerate(candidates):
                        mass[law][i] += Fraction(matched * data[word], denominator)
        background = self.background[cell]
        # Known forms retain empirical probabilities. One background pseudocount
        # reserves a common category for all spelling types unseen in this cell.
        prior = [Fraction(background[w] or 1, background.total()+1) for w in candidates]
        probabilities = {law: [(PRIOR_WORDS*p + m) / (PRIOR_WORDS+total)
                              for p, m in zip(prior, mass[law], strict=True)] for law in LAWS[1:]}
        return probabilities, total, len(pools)


def assignment(donors, a, b, audit=False):
    """Probability of the supplied orientation given the unordered target pair."""
    assert a.cell == b.cell and a.anchor_scaffold == b.anchor_scaffold
    assert a.anchor != b.anchor and a.target != b.target
    assert all(remote(x.anchor, y.target) for x in (a, b) for y in (a, b))
    targets = a.target, b.target
    if not any(w in donors.background[a.cell] for w in targets):
        return None
    one, n_one, groups_one = donors.matched(a.anchor, a.cell, targets, audit)
    two, n_two, groups_two = donors.matched(b.anchor, b.cell, targets, audit)
    probabilities = {'BASE': Fraction(1, 2)}
    for law in LAWS[1:]:
        original = one[law][0] * two[law][1]
        swapped = one[law][1] * two[law][0]
        probabilities[law] = original / (original + swapped)
    return probabilities, (n_one, n_two), (groups_one, groups_two)


def score(probabilities):
    return {law: log2(float(p)) for law, p in probabilities.items()}
