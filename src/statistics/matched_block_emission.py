"""Joint block laws with exact matching one-position letter marginals."""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate
from math import lcm, prod


ALPHABET = 'abcdefghijklmnopqrstuvwxyz'
WEIGHT = 8
LAWS = ('JOINT','LATENT','INDEPENDENT')


def block_role(index,count):
    return 'ONLY' if count==1 else 'FIRST' if index==0 else 'LAST' if index==count-1 else 'BODY'


def fit_counts(rows):
    exact,broad = defaultdict(Counter),defaultdict(Counter)
    for r in rows:
        for shape,chunk in r['pieces']:
            exact[shape][chunk] += 1
            broad[len(chunk)][chunk] += 1
    return exact,broad


def margins(counts,length):
    rows = [Counter() for _ in range(length)]
    for w,n in counts.items():
        assert len(w)==length
        for j,s in enumerate(w):
            rows[j][s] += n
    return rows


def sampler(counts):
    items = [(s,Fraction(n)) for s,n in sorted(counts.items()) if n]
    if not items:
        return (),()
    den = lcm(*(p.denominator for _,p in items))
    return tuple(s for s,_ in items),tuple(accumulate(int(p*den) for _,p in items))


def law(shape,fitted):
    exact,broad = fitted
    length = shape[-1]
    count = exact.get(shape,Counter())
    n = count.total()
    background = broad.get(length,Counter())
    denominator = 2*background.total()+len(ALPHABET)
    raw_margins = margins(count,length)
    prior = [{s:Fraction(2*row[s]+1,denominator) for s in ALPHABET} for row in margins(background,length)]
    independent = [{s:(m[s]+WEIGHT*r[s])/(n+WEIGHT) for s in ALPHABET}
                   for m,r in zip(raw_margins,prior,strict=True)]
    return dict(count=count,n=n,prior=prior,empirical=raw_margins,independent=independent,
                joint_sampler=sampler(count),latent_samplers=[sampler(c) for c in raw_margins],
                prior_samplers=[sampler(c) for c in prior],
                independent_samplers=[sampler(c) for c in independent])


def probabilities(word,distribution,audit=False):
    n = distribution['n']
    emp = distribution['empirical']
    broad = prod(c[s] for c,s in zip(distribution['prior'],word,strict=True))
    separate = prod(c[s] for c,s in zip(distribution['independent'],word,strict=True))
    j = distribution['count'][word]
    l = prod(c[s] for c,s in zip(emp,word,strict=True))
    if audit and n:
        weight = Fraction(n,n+WEIGHT)
        joint = (1-weight)*broad+weight*Fraction(j,n)
        latent = (1-weight)*broad+weight*Fraction(l,n**len(word))
    else:
        joint = (WEIGHT*broad+j)/(n+WEIGHT)
        latent = (WEIGHT*broad+(Fraction(l,n**(len(word)-1)) if n else 0))/(n+WEIGHT)
    return dict(JOINT=joint,LATENT=latent,INDEPENDENT=separate)


def pick(table,rng,audit):
    values,cumulative = table
    if len(values)==1:
        return values[0]
    x = rng.randrange(cumulative[-1])
    index = bisect_left(cumulative,x+1) if audit else bisect_right(cumulative,x)
    return values[index]


def draw(distribution,name,rng,audit=False):
    if name=='INDEPENDENT':
        tables = distribution['independent_samplers']
    elif rng.randrange(distribution['n']+WEIGHT)<WEIGHT:
        tables = distribution['prior_samplers']
    elif name=='JOINT':
        return pick(distribution['joint_sampler'],rng,audit)
    else:
        tables = distribution['latent_samplers']
    return ''.join(pick(t,rng,audit) for t in tables)
