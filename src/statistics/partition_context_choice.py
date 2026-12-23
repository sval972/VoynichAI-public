"""Pair actually recorded partitions of identical letters with their outside contexts."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, pairwise, product
from math import prod


def direction(a, b):
    return int(a > b) - int(a < b)


class Adjacencies:
    def __init__(self, book, folds, omitted):
        self.pairs = Counter()
        self.stock = Counter()
        for key, words in book.items():
            if folds[key[0]] not in omitted:
                self.pairs.update(pairwise(words))
                self.stock.update(words)
        self.mass = sum(self.stock.values()) + len(self.stock) + 1

    def factors(self, neighbors, partition):
        left, right = neighbors
        first, last = partition[0], partition[-1]
        return tuple(self.mass*self.pairs[pair]+8*(1+self.stock[word])
                     for pair, word in [((left, first), first), ((last, right), last)])


def outside(words, start, stop):
    assert 0 < start < stop < len(words)
    rest = words[:start]+words[stop:]
    return (words[start-1], words[stop]), Fraction(len(rest), sum(map(len, rest)))


def classify(book, folds, index, audit):
    @lru_cache(maxsize=15)
    def model(excluded):
        return Adjacencies(book, folds, excluded)

    @lru_cache(maxsize=65536)
    def context(loc):
        return outside(book[loc[:3]], *loc[3:])

    rows = []
    for text, choices in sorted(index.items()):
        tallies = defaultdict(Counter)
        for (ma, a), (mb, b) in combinations(sorted(choices.items()), 2):
            if not all(x != y for x, y in zip(ma, mb)):
                continue
            for x, y in product(sorted(a), sorted(b)):
                if x[:3] == y[:3]:
                    continue
                ga, gb = x[0], y[0]
                law = model(tuple(sorted({folds[ga], folds[gb]})))
                wa = book[x[:3]][x[3]:x[4]]
                wb = book[y[:3]][y[3]:y[4]]
                assert "".join(wa) == "".join(wb) == text[0]
                left, da = context(x)
                right, db = context(y)
                obs = law.factors(left, wa) + law.factors(right, wb)
                swap = law.factors(left, wb) + law.factors(right, wa)
                lexical = direction(prod(obs), prod(swap))
                density = direction(da, db)*direction(len(wa), len(wb))
                if audit:
                    odds = prod(Fraction(i,j) for i,j in zip(obs,swap))
                    assert lexical == direction(odds, 1)
                    assert density == direction(da*len(wa)+db*len(wb), da*len(wb)+db*len(wa))
                tallies[tuple(sorted({ga,gb}))][lexical,density] += 1
        if tallies:
            rows.append(dict(text=text, cells=[[gs, l, d, n] for gs, counts in sorted(tallies.items())
                                               for (l,d), n in sorted(counts.items())]))
    return rows


def summary(rows, omit=None):
    bykey = []
    totals = Counter()
    groups = set()
    for row in rows:
        cells = [c for c in row["cells"] if omit not in c[0]]
        n = sum(c[-1] for c in cells)
        if n:
            bykey.append([sum((1+c[j])*c[-1] for c in cells)/(2*n) for j in (1,2)])
            for gs,l,d,k in cells:
                totals[l,d] += k
                groups.update(gs)
    votes = [[sum(k for choice,k in totals.items() if choice[j] == v) for v in (-1,0,1)] for j in (0,1)]
    return dict(keys=len(bykey), pairs=sum(totals.values()), groups=sorted(groups), votes=votes,
                score=[sum(col)/len(bykey) for col in zip(*bykey)] if bykey else None)


def evaluate(rows):
    full = summary(rows)
    others = [summary(rows,g) for g in full["groups"]]
    scores = [x["score"] for x in [full,*others] if x["score"] is not None]
    low = [min(s[j] for s in scores) for j in (0,1)] if scores else None
    margin = [min(s[j]-s[1-j] for s in scores) for j in (0,1)] if scores else None
    support = full["keys"]>=10 and full["pairs"]>=20 and len(full["groups"])>=8 and len(scores)==1+len(others)
    return dict(**full, omission_min=low, advantage_min=margin, support=support,
                winners=[bool(support and low[j]>.60 and margin[j]>.05) for j in (0,1)])
