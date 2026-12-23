"""Proper binary prediction of whether a universally mapped spelling differs."""

from collections import Counter, defaultdict
from fractions import Fraction
from math import prod
from string import ascii_lowercase

from src.statistics.witness_edit_channel import region


LAWS = ('SHAPE','PROFILE','WORD')
ALPHABET = ascii_lowercase
SMOOTH = 8


def fit(events):
    totals, shapes, types = Counter(),defaultdict(Counter),defaultdict(Counter)
    sign_class, sign_shape = defaultdict(Counter),defaultdict(Counter)
    for word, shape, changed in events:
        totals[changed] += 1
        shapes[shape][changed] += 1
        types[word][changed] += 1
        for i,c in enumerate(word):
            slot = region(i,len(word))
            sign_class[changed,slot][c] += 1
            sign_shape[changed,shape,slot][c] += 1
    return totals,shapes,types,sign_class,sign_shape


def forecast(word, shape, fitted, audit=False):
    totals,shapes,types,sign_class,sign_shape = fitted
    shape_counts = shapes.get(shape,Counter())
    baseline = {}
    profile_weights = {}
    for outcome in (False,True):
        prior = Fraction(2*totals[outcome]+1,2*totals.total()+2)
        probability = (shape_counts[outcome]+SMOOTH*prior)/(shape_counts.total()+SMOOTH)
        baseline[outcome] = probability
        factors = []
        for i,c in enumerate(word):
            slot = region(i,len(word))
            broad = sign_class.get((outcome,slot),Counter())
            local = sign_shape.get((outcome,shape,slot),Counter())
            letter = Fraction(2*broad[c]+1,2*broad.total()+len(ALPHABET))
            factors.append((local[c]+SMOOTH*letter)/(local.total()+SMOOTH))
        profile_weights[outcome] = probability * prod(factors)
    lookup = types.get(word,Counter())
    word_probability = (lookup[True]+SMOOTH*baseline[True])/(lookup.total()+SMOOTH)
    profile = (1/(1+profile_weights[False]/profile_weights[True]) if audit
               else profile_weights[True]/sum(profile_weights.values()))
    result = dict(SHAPE=baseline[True], PROFILE=profile, WORD=word_probability)
    assert all(0<p<1 for p in result.values())
    return result
