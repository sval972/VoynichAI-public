"""Proper paired q forecasts for carried, stable or independently drawn phase."""

from collections import Counter, defaultdict
from math import exp, fsum, log, log1p

from src.statistics.marked_body_profiles import binary_mix


HALF = (log(.5),log(.5))
GRID = (0.,.125,.25,.5,1.)


def events(words,counts):
    assert len(words)==len(counts)>=3 and all(type(n) is int and n>0 for n in counts)
    offset = counts[0]
    rows = []
    for i,word in enumerate(words[1:],1):
        role = 'FINAL' if i==len(words)-1 else 'SECOND' if i==1 else 'BODY'
        coarse = (int(words[i-1].endswith('y')),role,i%2)
        fine = (*coarse,min(8,len(word)),min(8,counts[i]),min(8,counts[i-1]))
        rows.append((coarse,fine,offset%2,int(word.startswith('q'))))
        offset += counts[i]
    assert offset==sum(counts)
    return rows


def nuisance(lines):
    coarse = defaultdict(Counter)
    fine = defaultdict(Counter)
    total = Counter()
    for line in lines:
        for a,b,_,q in line:
            coarse[a][q] += 1
            fine[b][q] += 1
            total[q] += 1
    assert total.total()>0
    return total,coarse,fine


def base_logit(counts,coarse,fine):
    total,pc,pf = counts
    prior = (total[1]+.5)/(total.total()+1)
    a = pc.get(coarse,Counter())
    broad = (a[1]+24*prior)/(a.total()+24)
    b = pf.get(fine,Counter())
    p = (b[1]+32*broad)/(b.total()+32)
    return log(p)-log1p(-p)


def fixed(line,counts):
    return [(base_logit(counts,a,b),phase,q) for a,b,phase,q in line]


def log_bernoulli(q,x,audit):
    if audit:
        signed = x if q else -x
        return min(signed,0.)-log1p(exp(-abs(signed)))
    return q*x-max(0.,x)-log1p(exp(-abs(x)))


def emission(line,delta,audit=False):
    return [fsum(log_bernoulli(q,x+(delta if parity==s else -delta),audit) for x,parity,q in line)
            for s in (0,1)]


def fit_strength(lines,counts,audit=False):
    rows = [fixed(line,counts) for line in lines]
    options = [fsum(binary_mix(HALF,emission(line,d,audit),audit) for line in rows) for d in GRID]
    best = max(options)
    index = next(i for i,value in enumerate(options) if best-value<=1e-10)
    return GRID[index],options


def paired(a,b,odd,audit=False):
    assert odd in (0,1)
    reset = binary_mix(HALF,a,audit)+binary_mix(HALF,b,audit)
    stable = binary_mix(HALF,[a[i]+b[i] for i in (0,1)],audit)
    carried = binary_mix(HALF,[a[i]+b[i^odd] for i in (0,1)],audit)
    return dict(RESET=reset,STABLE=stable,CARRY=carried)
