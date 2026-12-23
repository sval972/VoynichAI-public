"""Transfer a context odds correction while keeping native sign marginals."""

from collections import Counter, defaultdict
from fractions import Fraction

from src.statistics.internal_context_distance import context_key


def fit(rows):
    base,near = defaultdict(Counter),defaultdict(Counter)
    for row in rows:
        for slot,sign in enumerate(row['letters']):
            key = context_key(row,slot,False)
            base[key[:3]][sign] += 1
            near[key][sign] += 1
    return base,near


def odds(row,table,context):
    a,b = row['letters']
    keys = [context_key(row,i,False) for i in (0,1)]
    left,right = (table.get(k if context else k[:3],Counter()) for k in keys)
    return Fraction((2*left[a]+1)*(2*right[b]+1),(2*left[b]+1)*(2*right[a]+1))


def exposed(row,fit):
    return tuple(fit[1].get(context_key(row,i,False),Counter()).total() for i in (0,1))


def probability(odds,audit=False):
    return 1/(1+1/odds) if audit else odds/(1+odds)


def transfer(row,native,source,audit=False):
    native_odds = odds(row,native[0],False)
    result = {'SHAPE':probability(native_odds,audit)}
    for name,fit in source.items():
        corrected = native_odds * odds(row,fit[1],True) / odds(row,fit[0],False)
        result[name] = probability(corrected,audit)
    return result
