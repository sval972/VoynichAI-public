"""Exact bounded spelling classes and two directional order laws."""

from collections import Counter, defaultdict
from fractions import Fraction
from math import prod


CAP = 128
ALPHABET_SIZE = 26


def trails(word, audit=False):
    """Return sorted distinct compatible spellings, or None above CAP."""
    edges = Counter(zip(word, word[1:]))
    answers = []
    if audit:
        outgoing = {a: sorted(b for x,b in edges if x==a) for a in set(word)}
        remaining = len(word)-1

        def walk(path, used):
            if len(answers)>CAP:
                return
            if len(path)-1==remaining:
                if path[-1]==word[-1]:
                    answers.append(path)
                return
            a = path[-1]
            for b in outgoing[a]:
                edge = a,b
                if used[edge]<edges[edge]:
                    used[edge] += 1
                    walk(path+b,used)
                    used[edge] -= 1

        walk(word[0],Counter())
    else:
        keys = tuple(sorted(edges))
        next_edges = {a: tuple(i for i,(x,_) in enumerate(keys) if x==a) for a in set(word)}
        counts = [edges[k] for k in keys]

        def walk(path):
            if len(answers)>CAP:
                return
            if len(path)==len(word):
                if path[-1]==word[-1]:
                    answers.append(path)
                return
            for i in next_edges[path[-1]]:
                if counts[i]:
                    counts[i] -= 1
                    walk(path+keys[i][1])
                    counts[i] += 1

        walk(word[0])
    if len(answers)>CAP:
        return None
    assert word in answers and len(answers)==len(set(answers))
    return tuple(sorted(answers))


def fit(rows):
    tables = defaultdict(Counter)
    words = set()
    for row in rows:
        role,w = row['role'],row['word']
        shape = role,len(w)
        words.add((role,w))
        for j,b in enumerate(w[1:],1):
            a = w[j-1]
            tables[shape,'BASE',a][b] += 1
            tables[shape,'POSITION',a,j][b] += 1
            if j>=2:
                tables[shape,'CHAIN',a,w[j-2]][b] += 1
    return tables,words


def weights(role,word,tables,audit=False):
    shape = role,len(word)
    parts = defaultdict(list)
    for j,b in enumerate(word[1:],1):
        a = word[j-1]
        broad = tables.get((shape,'BASE',a),Counter())
        prior = Fraction(2*broad[b]+1,2*broad.total()+ALPHABET_SIZE)
        for name,key in [('POSITION',j),('CHAIN',word[j-2] if j>=2 else None)]:
            cell = tables.get((shape,name,a,key),Counter())
            n = cell.total()
            if audit and n:
                p = Fraction(n,n+8)*Fraction(cell[b],n) + Fraction(8,n+8)*prior
            else:
                p = (cell[b]+8*prior)/(n+8)
            parts[name].append(p)
        parts['BASE'].append(prior)
    return {k:prod(ps) for k,ps in parts.items()}


def probabilities(role,words,tables,audit=False):
    raw = {word:weights(role,word,tables,audit) for word in words}
    assert len({p['BASE'] for p in raw.values()})==1
    totals = {k:sum(p[k] for p in raw.values()) for k in ('POSITION','CHAIN')}
    return {word:{k:p[k]/s for k,s in totals.items()} | dict(UNIFORM=Fraction(1,len(words)))
            for word,p in raw.items()}
