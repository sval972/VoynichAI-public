"""Page-level categorical row learning for the existing source-span process."""
from collections import Counter
from itertools import accumulate
from math import fsum
import numpy as np
from tools import E1918 as integration
from tools import E2198_span as spans

STRENGTH=20

class AdaptiveRows:
    """Normalized prequential rows, updated after every paid character."""
    def __init__(self,law,audit=False):
        self.law=law
        self.audit=audit
        self.counts=Counter()
        self.totals=Counter()

    def probability(self,a,b,c):
        return (STRENGTH*self.law.p[a,b,c]+self.counts[a,b,c])/(STRENGTH+self.totals[a,b])

    def row(self,a,b):
        if self.audit:
            return np.array([self.probability(a,b,c) for c in range(self.law.start)])
        values=STRENGTH*self.law.p[a,b].copy()
        for c in range(self.law.start):
            values[c]+=self.counts[a,b,c]
        return values/(STRENGTH+self.totals[a,b])

    def observe(self,a,b,c):
        self.counts[a,b,c]+=1
        self.totals[a,b]+=1

    def path(self,text):
        a=b=self.law.start
        probabilities=[]
        for char in text:
            c=self.law.index[char]
            probabilities.append(self.probability(a,b,c))
            self.observe(a,b,c)
            a,b=b,c
        return np.array(probabilities)

    def collapsed_bits(self):
        numerator=fsum(integration.rising_log(STRENGTH*self.law.p[a,b,c],n)
            for (a,b,c),n in sorted(self.counts.items()))
        denominator=fsum(integration.rising_log(STRENGTH,n) for _,n in sorted(self.totals.items()))
        return numerator-denominator

    def export(self):
        return [[a,b,c,n] for (a,b,c),n in sorted(self.counts.items())]

def draw_adaptive(length,pool,law,rows,onset,persistence,rng,audit=False):
    """Emit from reinforced rows or a source pointer, then update all counts."""
    address=None
    a=b=law.start
    output=[]
    if not audit:
        letters,valid=spans.original.pool_arrays(pool,law.alphabet,False)
    for _ in range(length):
        if address is None and pool and rng.random()<onset:
            address=rng.randrange(len(pool))
        if address is None:
            weights=rows.row(a,b)
            if audit:
                c=rng.choices(range(law.start),weights=weights,k=1)[0]
            else:
                c=rng.choices(range(law.start),cum_weights=tuple(accumulate(weights)),k=1)[0]
        elif audit:
            char,following=pool[address]
            c=law.index[char]
            following=following and address+1<len(pool)
            address=address+1 if following and rng.random()<persistence else None
        else:
            c=int(letters[address])
            address=address+1 if valid[address] and rng.random()<persistence else None
        output.append(law.alphabet[c])
        rows.observe(a,b,c)
        a,b=b,c
    return "".join(output)
