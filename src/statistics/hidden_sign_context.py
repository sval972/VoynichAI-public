"""Normalized sign forecasts from independent, interactive and full-word contexts."""

from collections import Counter, defaultdict
from fractions import Fraction
from string import ascii_lowercase


ALPHABET = ascii_lowercase
SMOOTH = 8
LAWS = ('ADDITIVE','JOINT','TEMPLATE')


def targets(word, role):
    for slot,i in enumerate((1,len(word)-2)):
        shape = role,len(word),slot
        yield dict(shape=shape,previous=word[i-1],following=word[i+1],
                   masked=word[:i]+'*'+word[i+1:],true=word[i])


def fit(rows):
    shape,left,right,both,word = (defaultdict(Counter) for _ in range(5))
    for r in rows:
        s,a,b,x = (r[k] for k in ('shape','previous','following','true'))
        shape[s][x] += 1
        left[s,a][x] += 1
        right[s,b][x] += 1
        both[s,a,b][x] += 1
        word[s,r['masked']][x] += 1
    return shape,left,right,both,word


def posterior(counts, prior):
    denominator = counts.total()+SMOOTH
    return {k:(counts[k]+SMOOTH*p)/denominator for k,p in prior.items()}


def forecast(row, fitted, audit=False):
    base,left,right,both,word = fitted
    s,a,b = (row[k] for k in ('shape','previous','following'))
    counts = base.get(s,Counter())
    prior = {k:Fraction(2*counts[k]+1,2*counts.total()+len(ALPHABET)) for k in ALPHABET}
    p_l = posterior(left.get((s,a),Counter()),prior)
    p_r = posterior(right.get((s,b),Counter()),prior)
    weights = {k:p_l[k]*p_r[k]/prior[k] for k in ALPHABET}
    if audit:
        pivot = weights[ALPHABET[0]]
        relative = {k:v/pivot for k,v in weights.items()}
        normalizer = sum(relative.values())
        additive = {k:v/normalizer for k,v in relative.items()}
    else:
        total = sum(weights.values())
        additive = {k:v/total for k,v in weights.items()}
    joint = posterior(both.get((s,a,b),Counter()),additive)
    template = posterior(word.get((s,row['masked']),Counter()),joint)
    result = dict(ADDITIVE=additive,JOINT=joint,TEMPLATE=template)
    assert all(sum(x.values())==1 and min(x.values())>0 for x in result.values())
    return result
