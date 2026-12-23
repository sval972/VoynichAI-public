"""Positive adjacent-piece couplings with exact shared margins."""

from collections import Counter, defaultdict
from fractions import Fraction

from src.statistics import matched_block_emission as emission


ALPHABET = emission.ALPHABET
LAWS = ('CARRY','LATENT','RESET')


def pair_counts(rows):
    tables = defaultdict(Counter)
    for r in rows:
        pieces = r['pieces']
        for (left,a),(right,b) in zip(pieces,pieces[1:]):
            tables[left,right][a[-1],b[0]] += 1
    return tables


def coupling(left,right,counts):
    m = left['independent'][-1]
    n = right['independent'][0]
    u = Counter()
    v = Counter()
    for (a,b),k in counts.items():
        u[a] += k
        v[b] += k
    total = counts.total()
    if not total:
        return dict(m=m,n=n,counts=counts,total=0,alpha=Fraction(0))
    bounds = [Fraction(1,2)]
    bounds.extend(m[a]*total/(2*k) for a,k in u.items())
    bounds.extend(n[b]*total/(2*k) for b,k in v.items())
    alpha = min(bounds)
    ru = {a:m[a]-alpha*Fraction(u[a],total) for a in ALPHABET}
    rv = {b:n[b]-alpha*Fraction(v[b],total) for b in ALPHABET}
    assert sum(ru.values())==sum(rv.values())==1-alpha
    assert min(ru.values())>0 and min(rv.values())>0
    return dict(m=m,n=n,counts=counts,total=total,alpha=alpha,u=u,v=v,ru=ru,rv=rv)


def paired(c,a,b,audit=False):
    m,n,total,alpha = (c[k] for k in ('m','n','total','alpha'))
    reset = m[a]*n[b]
    if not total:
        return reset,reset,reset
    u,v = c['u'][a],c['v'][b]
    if audit:
        residual = c['ru'][a]*(c['rv'][b]/(1-alpha))
        carry = alpha*Fraction(c['counts'][a,b],total)+residual
        latent = alpha*Fraction(u,total)*Fraction(v,total)+residual
    else:
        residual = c['ru'][a]*c['rv'][b]/(1-alpha)
        carry = residual+alpha*Fraction(c['counts'][a,b],total)
        latent = residual+alpha*Fraction(u*v,total*total)
    assert carry>0 and latent>0
    return carry,latent,reset


def starts(c,a):
    m,n,total,alpha = (c[k] for k in ('m','n','total','alpha'))
    if not total or not c['u'][a]:
        residual = c['rv'] if total else n
        table = emission.sampler(residual)
        return table,table
    base = c['ru'][a]/(1-alpha)
    carry,latent = {},{}
    for b,r in c['rv'].items():
        carry[b] = base*r+alpha*Fraction(c['counts'][a,b],total)
        latent[b] = base*r+alpha*Fraction(c['u'][a]*c['v'][b],total**2)
    assert sum(carry.values())==sum(latent.values())==m[a]
    return emission.sampler(carry),emission.sampler(latent)


def conditioned_piece(distribution,b):
    words = Counter({w:n for w,n in distribution['count'].items() if w[0]==b})
    prior = emission.WEIGHT*distribution['prior'][0][b]
    sampler = emission.sampler(dict(PRIOR=prior,EMPIRICAL=words.total()))
    return sampler,emission.sampler(words),distribution['prior_samplers'][1:]


def draw_piece(table,b,rng,audit):
    selector,empirical,prior = table
    if emission.pick(selector,rng,audit)=='EMPIRICAL':
        return emission.pick(empirical,rng,audit)
    return b+''.join(emission.pick(t,rng,audit) for t in prior)
