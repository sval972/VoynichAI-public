"""Exact repeat changes and fixed-inventory placement in aligned readings."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import comb
from random import Random


def pair_counts(written, expanded, audit=False):
    """Return stable, merge, split, neither for the same occurrence pairs."""
    assert len(written)==len(expanded)
    if audit:
        flags = Counter((w1==w2,e1==e2)
                        for (w1,e1),(w2,e2) in combinations(zip(written,expanded,strict=True),2))
        return tuple(flags[w,e] for w,e in ((True,True),(True,False),(False,True),(False,False)))
    total = comb(len(written),2)
    stable = sum(comb(n,2) for n in Counter(zip(written,expanded,strict=True)).values())
    surface = sum(comb(n,2) for n in Counter(written).values())
    source = sum(comb(n,2) for n in Counter(expanded).values())
    return stable,surface-stable,source-stable,total-surface-source+stable


def equal_probability(a,b,same,audit=False):
    if same:
        assert a==b and a.total()>=2
        denominator = a.total()*(a.total()-1)
        if audit:
            # Ordered labeled draws. The unavailable self is subtracted per type.
            numerator = sum(a[word]*b[word]-a[word] for word in a)
        else:
            numerator = 2*sum(comb(n,2) for n in a.values())
    else:
        denominator = a.total()*b.total()
        numerator = (sum(nx*ny for (x,nx),(y,ny) in product(a.items(),b.items()) if x==y)
                     if audit else sum(n*b[word] for word,n in a.items()))
    return Fraction(numerator,denominator)


def run_role(i,n):
    return 'single' if n==1 else 'first' if i==0 else 'last' if i==n-1 else 'body'


class Frame:
    def __init__(self, rows):
        self.written = []
        self.choices = defaultdict(list)
        self.groups = []
        self.run_ranges = []
        self.keys = []
        for row in rows:
            fac,dipl = row['forms']['facs'],row['forms']['dipl']
            assert len(fac)==len(dipl) and len(fac)>0
            start = len(self.written)
            self.run_ranges.append((start,start+len(fac)))
            self.groups.append(row['page'])
            for i,(a,b) in enumerate(zip(fac,dipl,strict=True)):
                key = row['page'],b,run_role(i,len(fac))
                self.choices[key].append(len(self.written))
                self.keys.append(key)
                self.written.append(a)
        self.counts = {k:Counter(self.written[i] for i in slots) for k,slots in self.choices.items()}
        self.movable = [(k,slots) for k,slots in sorted(self.choices.items()) if len(self.counts[k])>1]


def run_reference(keys, frame, audit=False):
    if audit:
        pairs = Counter(tuple(sorted((a,b))) for a,b in combinations(keys,2))
    else:
        groups = Counter(keys)
        pairs = {(a,b):groups[a]*groups[b] for a,b in combinations(sorted(groups),2)}
        pairs.update({(a,a):comb(n,2) for a,n in groups.items() if n>=2})
    stable,merge,variable = Fraction(0),Fraction(0),0
    for (a,b),n in pairs.items():
        p = equal_probability(frame.counts[a],frame.counts[b],a==b,audit)
        if a[1]==b[1]:
            stable += n*p
        else:
            merge += n*p
        variable += n if 0<p<1 else 0
    return stable,merge,variable


def draw(frame,seed,audit=False):
    rng = Random(seed)
    assigned = list(range(len(frame.written)))
    for _,slots in frame.movable:
        if audit:
            donors = list(slots)
            for i in range(len(donors)-1,0,-1):
                j = rng.randrange(i+1)
                donors[i],donors[j] = donors[j],donors[i]
        else:
            donors = list(slots)
            rng.shuffle(donors)
        for i,donor in zip(slots,donors,strict=True):
            assigned[i] = donor
    return assigned


def surface_count(words):
    return sum(comb(n,2) for n in Counter(words).values())
