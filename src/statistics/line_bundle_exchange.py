"""Compare exact joint and separate exchange of reversible piece columns."""

from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from math import prod


def distance(a,b,audit=False):
    if audit:
        return sum(x!=y for x,y in zip(a,b,strict=True))
    return len([j for j in range(len(a)) if a[j]!=b[j]])


def pair_laws(left,right,same,audit=False):
    pairs = [(a,b) for i,a in enumerate(left) for j,b in enumerate(right) if not same or i!=j]
    n = len(pairs)
    assert n>0
    b = [distance(''.join(a),''.join(b),audit) for a,b in pairs]
    bundle = tuple(Fraction(b.count(k),n) for k in range(2))
    p = []
    for j in range(len(left[0])):
        d = [distance(a[j],b[j],audit) for a,b in pairs]
        p.append(tuple(Fraction(d.count(k),n) for k in range(2)))
    if audit:
        split = prod(a for a,_ in p),sum(
            one*prod(z for j,(z,_) in enumerate(p) if i!=j) for i,(_,one) in enumerate(p))
    else:
        zero,one = Fraction(1),Fraction()
        for z,o in p:
            zero,one = zero*z,one*z+zero*o
        split = zero,one
    return bundle,split


def measure(pieces,audit=False):
    keys,groups = [],defaultdict(list)
    joined = [''.join(w) for w in pieces]
    widths = [tuple(map(len,w)) for w in pieces]
    for i,w in enumerate(pieces):
        role = 'FIRST' if i==0 else 'LAST' if i==len(pieces)-1 else 'BODY'
        key = widths[i],role,joined[i].startswith('q'),joined[i].endswith('y')
        keys.append(key)
        groups[key].append(w)
    cache = {}
    result = {label:dict(pairs=0,observed=[0,0],bundle=[Fraction(),Fraction()],
                         split=[Fraction(),Fraction()],mobile=[0,0])
              for label in ('ALL','ADJACENT')}
    for i,j in combinations(range(len(pieces)),2):
        if widths[i]!=widths[j]:
            continue
        a,b = sorted((keys[i],keys[j]))
        if (a,b) not in cache:
            cache[a,b] = pair_laws(groups[a],groups[b],a==b,audit)
        joint,separate = cache[a,b]
        d = distance(joined[i],joined[j],audit)
        for label in ('ALL','ADJACENT') if j==i+1 else ('ALL',):
            r = result[label]
            r['pairs'] += 1
            for k in range(2):
                r['observed'][k] += d==k
                r['bundle'][k] += joint[k]
                r['split'][k] += separate[k]
                r['mobile'][k] += joint[k]!=separate[k]
    assert tuple(result['ALL']['bundle'])==tuple(result['ALL']['observed'])
    return result
