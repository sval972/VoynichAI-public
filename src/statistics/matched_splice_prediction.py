"""Normalized whole-interior forecasts from equally sized donor stocks."""

from collections import Counter, defaultdict
from fractions import Fraction
from math import prod


ALPHABET = 'abcdefghijklmnopqrstuvwxyz'
ACTIVE = Fraction(1,8)


def shape(word):
    return len(word),word[0],word[-1]


def category(word,first,last):
    return int(word[0]==first)+2*int(word[-1]==last)


def fit(rows):
    tables = defaultdict(Counter)
    for r in rows:
        role,w = r['role'],r['word']
        full = shape(w)
        for j in range(1,len(w)-1):
            tables['POSITION',role,len(w),j][w[j]] += 1
            tables['EDGES',role,full,j][w[j]] += 1
            tables['CHAIN',role,full,j,w[max(0,j-2):j]][w[j]] += 1
    return tables


def baseline(role,word,tables,audit=False):
    parts = []
    full = shape(word)
    for j in range(1,len(word)-1):
        w = word[j]
        pos = tables.get(('POSITION',role,len(word),j),Counter())
        p = Fraction(2*pos[w]+1,2*pos.total()+len(ALPHABET))
        keys = [('EDGES',role,full,j),('CHAIN',role,full,j,word[max(0,j-2):j])]
        for k in keys:
            cell = tables.get(k,Counter())
            n = cell.total()
            if audit and n:
                p = Fraction(n,n+8)*Fraction(cell[w],n)+Fraction(8,n+8)*p
            else:
                p = (cell[w]+8*p)/(n+8)
        parts.append(p)
    return prod(parts)


def pools(words):
    return ({w for w,c in words if c&1},{w for w,c in words if c&2},
            {w for w,c in words if c==3})


def support(local,remote):
    if not local[2]:
        return 'NO_LOCAL_EDIT_DONOR'
    if len(local[0])*len(local[1])<=len(local[2]):
        return 'NO_LOCAL_DISTINCT_SPLICE_DONORS'
    if tuple(map(len,local))!=tuple(map(len,remote)):
        return 'INSUFFICIENT_MATCHED_OFF_FOLD_DONORS'
    assert len(remote[0])*len(remote[1])>len(remote[2])
    return 'SCORED'


def splice(word,pool,audit=False):
    prefix,suffix,both = pool
    n = len(prefix)*len(suffix)-len(both)
    assert n>0
    good = 0
    cuts = range(2,len(word)-1)
    for k in cuts:
        a = {w for w in prefix if w[:k]==word[:k]}
        b = {w for w in suffix if w[k:]==word[k:]}
        if audit:
            good += sum(x!=y for x in a for y in b)
        else:
            good += len(a)*len(b)-len(a&b)
    return Fraction(good,n*len(cuts))


def edit(word,pool,audit=False):
    donors = pool[2]
    assert donors
    if audit:
        possible = {word[:i]+x+word[i+1:] for i in range(1,len(word)-1) for x in ALPHABET if x!=word[i]}
        good = len(donors&possible)
    else:
        good = sum(sum(x!=y for x,y in zip(word,d,strict=True))==1 for d in donors)
    return Fraction(good,len(donors)*(len(word)-2)*(len(ALPHABET)-1))


def predict(role,word,tables,local,remote,audit=False):
    p = baseline(role,word,tables,audit)
    active = dict(EDIT=edit(word,local,audit),SPLICE_PAGE=splice(word,local,audit),
                  SPLICE_CONTROL=splice(word,remote,audit))
    probabilities = {k:(1-ACTIVE)*p+ACTIVE*v for k,v in active.items()}
    return probabilities | dict(BASE=p),active
