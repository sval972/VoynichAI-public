"""Exact scaffold orbits and transitive versus word-pair order forecasts."""

from bisect import bisect_left, bisect_right
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations
from math import log, sqrt

import numpy as np

from src.statistics.context_transfer import remote


RIDGE = 4.
FIT_TOLERANCE = 1e-7
FIT_ITERATIONS = 2000
MIN_PAIR_GROUPS = 2
MIN_PAIR_EVENTS = 4
LAWS = ('SCAFFOLD', 'RANK', 'PAIR')


@dataclass(frozen=True)
class Event:
    a: str
    b: str
    positive: int
    negative: int
    adjacent: int
    positive_slots: int
    negative_slots: int

    @property
    def count(self):
        return self.positive+self.negative

    @property
    def mutable(self):
        return self.positive_slots>0 and self.negative_slots>0

    @property
    def offset(self):
        assert self.mutable
        return log(self.positive_slots/self.negative_slots)


def orientations(left, right, audit=False):
    """Counts for ordered nonadjacent position pairs of two labeled types."""
    if audit:
        return (sum(j-i>=2 for i in left for j in right),
                sum(i-j>=2 for i in left for j in right))
    return (sum(len(right)-bisect_left(right,i+2) for i in left),
            sum(bisect_right(right,i-2) for i in left))


def project(words, scaffolds, audit=False):
    """Retain all eligible interior type pairs, including immobile rows."""
    assert len(words)==len(scaffolds) and None not in scaffolds
    by_word, by_key = defaultdict(list), defaultdict(list)
    for i in range(1,len(words)-1):
        by_word[words[i]].append(i)
        by_key[scaffolds[i]].append(i)
    for a,b in combinations(sorted(by_word),2):
        if not remote(a,b):
            continue
        left,right = by_word[a],by_word[b]
        positive,negative = orientations(left,right,audit)
        eligible = by_key[scaffolds[left[0]]],by_key[scaffolds[right[0]]]
        pos_slots,neg_slots = orientations(*eligible,audit)
        assert not positive or pos_slots>0
        assert not negative or neg_slots>0
        yield Event(a,b,positive,negative,len(left)*len(right)-positive-negative,pos_slots,neg_slots)


def logistic(values):
    return np.exp(-np.logaddexp(0.,-values))


def rank_fit(a,b,offset,positive,count,words):
    """Convex ridge fit with an analytic curvature bound and residual gate."""
    degree = np.bincount(a,weights=count,minlength=words)+np.bincount(b,weights=count,minlength=words)
    curvature = RIDGE+max(degree)/2
    momentum = (sqrt(curvature)-sqrt(RIDGE))/(sqrt(curvature)+sqrt(RIDGE))
    rank = np.zeros(words)
    prior = rank.copy()

    def derivative(value):
        errors = positive-count*logistic(offset+value[a]-value[b])
        return (np.bincount(a,weights=errors,minlength=words)
                - np.bincount(b,weights=errors,minlength=words)-RIDGE*value)

    for iteration in range(1,FIT_ITERATIONS+1):
        gradient = derivative(rank)
        if max(abs(gradient)) <= FIT_TOLERANCE:
            return rank, iteration, float(max(abs(gradient)))
        step = rank+momentum*(rank-prior)
        rank,prior = step+derivative(step)/curvature,rank
    raise ValueError('Transitive rank convergence gate')


def fit(observations):
    """Fit each orientation model to the same informative off-group rows."""
    rows = [(group,e) for group,e in observations if e.mutable and e.count]
    if not rows:
        return {},{},dict(words=0,events=0,pairs=0,iterations=0,gradient=0.)
    words = sorted({word for _,e in rows for word in (e.a,e.b)})
    index = {word:i for i,word in enumerate(words)}
    a,b = (np.array([index[getattr(e,side)] for _,e in rows],dtype=np.int64) for side in ('a','b'))
    positive = np.array([e.positive for _,e in rows],dtype=float)
    count = np.array([e.count for _,e in rows],dtype=float)
    offsets = np.array([e.offset for _,e in rows])
    rank,iterations,gradient = rank_fit(a,b,offsets,positive,count,len(words))
    support = defaultdict(set)
    mass = defaultdict(int)
    for group,event in rows:
        pair = event.a,event.b
        support[pair].add(group)
        mass[pair] += event.count
    pairs = sorted(pair for pair,groups in support.items()
                   if len(groups)>=MIN_PAIR_GROUPS and mass[pair]>=MIN_PAIR_EVENTS)
    pair_index = {pair:i for i,pair in enumerate(pairs)}
    matching = [(i,pair_index[e.a,e.b]) for i,(_,e) in enumerate(rows) if (e.a,e.b) in pair_index]
    if matching:
        indexes,ids = map(np.array,zip(*matching,strict=True))
        offsets = (offsets+rank[a]-rank[b])[indexes]
        target, amount = positive[indexes], count[indexes]
        bounds = np.bincount(ids,weights=amount,minlength=len(pairs))/RIDGE+1.
        lo,hi = -bounds,bounds
        for _ in range(48):
            middle = (lo+hi)/2
            errors = target-amount*logistic(offsets+middle[ids])
            gradient_pair = np.bincount(ids,weights=errors,minlength=len(pairs))-RIDGE*middle
            lo = np.where(gradient_pair>0,middle,lo)
            hi = np.where(gradient_pair>0,hi,middle)
        effects = dict(zip(pairs,map(float,(lo+hi)/2),strict=True))
    else:
        effects = {}
    return dict(zip(words,map(float,rank),strict=True)),effects,dict(
        words=len(words),events=int(sum(count)),pairs=len(pairs),iterations=iterations,gradient=gradient)


def loss(logit, event):
    """Base-two log probability of observed orientations, in occurrence units."""
    return -float(event.positive*np.logaddexp(0.,-logit)+event.negative*np.logaddexp(0.,logit))/log(2)


def scores(event, rank, effects):
    if not event.mutable:
        return dict.fromkeys(LAWS,0.)
    offset = event.offset
    ranked = offset+rank.get(event.a,0.)-rank.get(event.b,0.)
    adjusted = ranked+effects.get((event.a,event.b),0.)
    return dict(zip(LAWS,(loss(x,event) for x in (offset,ranked,adjusted)),strict=True))
