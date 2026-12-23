"""Exact certificates for bounds on three contiguous string stocks."""
from collections import Counter
from itertools import accumulate
from math import ceil
import re
import numpy as np

COMPOUNDS = {"ckh":"K","cth":"T","cph":"P","cfh":"F","ch":"C","sh":"S"}


def units(word, compound):
    if not re.fullmatch("[a-z]+",word):
        raise ValueError("Nonliteral reading")
    if not compound:
        return word
    return re.sub(r"c[ktpf]h|ch|sh",lambda m:COMPOUNDS[m[0]],word)


def splits(word):
    return [(word[:i],word[i:j],word[j:]) for i in range(len(word)+1)
            for j in range(i,len(word)+1)]


def dimension(counts):
    sizes = [len(c) for c in counts]
    return max(sizes),sum(sizes),sum(x*x for x in sizes)


def upper(words, options):
    freq = [Counter() for _ in range(3)]
    for alts in options:
        for s in range(3):
            freq[s].update({p[s] for p in alts})
    balanced = [tuple(w if s==i%3 else "" for s in range(3)) for i,w in enumerate(words)]
    balanced_stocks = [sorted({c[s] for c in balanced}) for s in range(3)]
    best = dimension(balanced_stocks),balanced_stocks,balanced
    for direction in (1,-1):
        counts = [Counter() for _ in range(3)]
        fits = [None]*len(words)
        by_len = sorted(range(len(words)),key=lambda i:(-len(words[i]),words[i]))[::direction]
        for sweep in range(4):
            for i in by_len[::(-1 if sweep%2 else 1)]:
                if fits[i]:
                    for c,p in zip(counts,fits[i]):
                        c[p] -= 1
                        if c[p]==0:
                            del c[p]
                def cost(split):
                    sizes = [len(c)+(p not in c) for c,p in zip(counts,split)]
                    priority = sum(1/f[p] for f,p in zip(freq,split))
                    return max(sizes),sum(sizes),sum(x*x for x in sizes),priority,split
                fits[i] = min(options[i],key=cost)
                for c,p in zip(counts,fits[i]):
                    c[p] += 1
            key = dimension(counts)
            if best is None or key < best[0]:
                best = key,[sorted(c) for c in counts],list(fits)
    return dict(stocks=best[1],cuts=best[2],upper=best[0][0])


def capacity(costs, budgets, errors):
    """First k for which the necessary charge fits in the k largest budgets per slot."""
    required = sum(sorted(costs,reverse=True)[errors:])
    prefixes = [[0,*accumulate(sorted(b,reverse=True))] for b in budgets]
    for k in range(max(map(len,prefixes))):
        if sum(p[min(k,len(p)-1)] for p in prefixes)>=required:
            return k
    raise AssertionError("Budgets do not cover charges")


def product_lower(n):
    k=0
    while k**3<n:
        k+=1
    return k


def dual(words, options, rounds=180):
    # A coordinate is (word, slot, piece). A stock is shared across words.
    coords = []
    pieces = []
    flat = []
    offsets = []
    for w,alts in zip(words,options):
        offsets.append(len(flat))
        local = {}
        for cut in alts:
            row = []
            for s,p in enumerate(cut):
                if (s,p) not in local:
                    local[s,p] = len(coords)
                    coords.append((w,s,p))
                    pieces.append((s,p))
                row.append(local[s,p])
            flat.append(row)
    keys = sorted(set(pieces))
    index = {p:i for i,p in enumerate(keys)}
    piece_ids = np.array([index[p] for p in pieces])
    by_slot = [np.array([i for i,(slot,_) in enumerate(keys) if slot==s]) for s in range(3)]
    cuts = np.asarray(flat)
    starts = np.asarray(offsets)
    owners = np.repeat(np.arange(len(words)),np.diff([*offsets,len(flat)]))
    degree = np.bincount(piece_ids)[piece_ids]
    rates = np.maximum(1,4096//degree)
    prices = rates.copy()
    errors = sorted({0,1,ceil(.02*len(words))})
    best = {e:product_lower(max(0,len(words)-e)) for e in errors}
    certs = {}
    for r in range(rounds):
        charges = prices[cuts].sum(axis=1)
        least = np.minimum.reduceat(charges,starts)
        budgets = np.zeros(len(keys),dtype=np.int64)
        np.add.at(budgets,piece_ids,prices)
        ordered = [b[np.argsort(-budgets[b],kind="stable")] for b in by_slot]
        for e in errors:
            k = capacity(least.tolist(),[budgets[b].tolist() for b in ordered],e)
            if k>best[e]:
                best[e] = k
                certs[e] = [[*coords[i],int(prices[i])] for i in np.flatnonzero(prices)]
        target = 44 if r%4==0 else best[0]
        active = np.zeros(len(keys),dtype=bool)
        for b in ordered:
            active[b[:target]] = True
        winners = np.minimum.reduceat(np.where(charges==least[owners],np.arange(len(flat)),len(flat)),starts)
        step = np.maximum(1,rates//(2+r//9))
        prices -= step*active[piece_ids]
        selected = cuts[winners].ravel()
        prices[selected] += step[selected]
        np.maximum(prices,0,out=prices)
    return dict(lower=best,prices=certs)


def fit(counter):
    words = sorted(counter)
    if not words:
        raise ValueError("Empty panel")
    options = [splits(w) for w in words]
    return dict(words=words,counts=[counter[w] for w in words],
                **upper(words,options),**dual(words,options))
