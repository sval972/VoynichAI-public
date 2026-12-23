"""Exact fixed-length Markov run moments with or without an acceptor."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from math import lcm


def fit(words,alphabet):
    counts = defaultdict(Counter)
    for w in words:
        for a,b in zip(('',*w),w):
            counts[a][b] += 1
    raw = {a:{b:2*counts[a][b]+1 for b in alphabet} for a in ('',*alphabet)}
    totals = {a:sum(r.values()) for a,r in raw.items()}
    scale = lcm(*totals.values())
    weights = {a:{b:n*(scale//totals[a]) for b,n in r.items()} for a,r in raw.items()}
    assert all(sum(r.values())==scale for r in weights.values())
    return weights,scale


def next_age(age,c,sign):
    return min(age+1,3) if c==sign else 0


def forward(transitions,accepting,weights,sign,maximum,budget):
    current = {(0,'',0):[1,0,0,0]}
    output = {}
    for length in range(1,maximum+1):
        budget()
        new = defaultdict(lambda:[0,0,0,0])
        for (state,prev,age),values in current.items():
            for c,t in transitions[state].items():
                k = next_age(age,c,sign)
                w = weights[prev][c]
                dest = new[t,c,k]
                for j,x in enumerate(values):
                    dest[j] += x*w
                if c==sign and age<3:
                    dest[k] += values[0]*w
        current = new
        totals = [0,0,0,0]
        for (s,_,_),value in current.items():
            if accepting[s]:
                for j,x in enumerate(value):
                    totals[j] += x
        output[length] = totals
    return output


def reference(transitions,accepting,weights,sign,maximum,budget):
    @lru_cache(None)
    def suffix(state,prev,length):
        if not length:
            return int(accepting[state])
        return sum(weights[prev][c]*suffix(t,c,length-1) for c,t in transitions[state].items())

    impulses = [None]
    current = {(0,'',0):1}
    for length in range(1,maximum+1):
        budget()
        new = defaultdict(int)
        hit = defaultdict(lambda:[0,0,0])
        for (state,prev,age),mass in current.items():
            for c,t in transitions[state].items():
                k = next_age(age,c,sign)
                contribution = mass*weights[prev][c]
                new[t,c,k] += contribution
                if c==sign and age<3:
                    hit[t,c][k-1] += contribution
        current = new
        impulses.append(hit)
    out = {}
    for length in range(1,maximum+1):
        budget()
        terms = [suffix(0,'',length),0,0,0]
        for step in range(1,length+1):
            for (state,prev),reward in impulses[step].items():
                end = suffix(state,prev,length-step)
                for i,x in enumerate(reward,1):
                    terms[i] += x*end
        out[length] = terms
    return out


def distribution(transitions,accepting,weights,scale,sign,maximum,audit,budget):
    worker = reference if audit else forward
    counts = worker(transitions,accepting,weights,sign,maximum,budget)
    result = {}
    for n,(mass,a,b,c) in counts.items():
        assert 0<=c<=b<=a<=n*mass and 0<=mass<=scale**n
        result[n] = dict(acceptance=Fraction(mass,scale**n),
                         reward=[Fraction(x,mass) for x in (a,b,c)] if mass else None)
    return result
