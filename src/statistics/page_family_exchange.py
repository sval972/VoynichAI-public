"""Proper binary comparison of spellings exchanged across fixed equality slots."""

from collections import defaultdict
from itertools import combinations
from math import exp, fsum, log, log1p


LAWS = ('LOCAL', 'LINE', 'FLAT')
CAP = log(4)
LOG2 = log(2)


def linked(near, a, b):
    return (min(a,b),max(a,b)) in near


def exchanges(page, audit, budget):
    frequencies, near = page['frequencies'], page['near']
    neighbors = [defaultdict(dict),defaultdict(dict)]
    if not audit:
        for table, graph in zip(frequencies, neighbors, strict=True):
            for (a,b), n in table.items():
                graph[a][b] = graph[b][a] = n
    nominal = 0
    informative = []
    for cell in page['cells']:
        for a,b in combinations(cell, 2):
            nominal += 1
            if audit:
                delta = []
                for table in frequencies:
                    change = 0
                    swap = {a:b,b:a}
                    for (i,j), n in table.items():
                        if i in swap or j in swap:
                            change += n * (linked(near,i,j) - linked(near,swap.get(i,i),swap.get(j,j)))
                    delta.append(change)
            else:
                delta = [sum(n * (linked(near,a,x)-linked(near,b,x)) for x,n in graph[a].items() if x!=b)
                         + sum(n * (linked(near,b,x)-linked(near,a,x)) for x,n in graph[b].items() if x!=a)
                         for graph in neighbors]
            if any(delta):
                informative.append((a,b,delta[1],sum(delta)))
        budget()
    return nominal,informative


def logistic(z):
    if z >= 0:
        return 1/(1+exp(-z))
    e = exp(z)
    return e/(1+e)


def fit(weighted_changes):
    def derivative(beta):
        return fsum(weight*d*logistic(-beta*d) for d,weight in weighted_changes)

    if derivative(0) <= 0:
        return 0.
    if derivative(CAP) >= 0:
        return CAP
    lower,upper = 0.,CAP
    for _ in range(56):
        mid = (lower+upper)/2
        if derivative(mid)>0:
            lower = mid
        else:
            upper = mid
    return (lower+upper)/2


def log_score(delta, beta):
    """Log2 probability of original among the two equally supplied layouts."""
    z = -beta*delta
    return -(max(z,0) + log1p(exp(-abs(z))))/LOG2
