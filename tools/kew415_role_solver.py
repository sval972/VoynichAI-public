"""Exact global role allocation for complete coordinate-cipher inscriptions."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "envs/E747_sat_site_v2"))
from pysat.card import CardEnc
from pysat.examples.rc2 import RC2
from pysat.formula import IDPool, WCNF

CLASSES = ("A", "B", "AB", "ABN", "N")
CAPS = (2, 2, 4, 1, 7)


def accepts(word, key, unordered=False, free_phase=True):
    if unordered:
        counts = {(0, 0, 0)}
        for sign in word:
            counts = {tuple(n + int(i == j) for j, n in enumerate(row))
                      for row in counts for i, role in enumerate("ABN") if role in key.get(sign, "")}
        return any(a == b and 0 < a and n <= a for a, b, n in counts)
    for first, second in ("AB", "BA") if free_phase else ("AB",):
        reached = {0}
        for i in range(len(word)-1):
            if i not in reached or first not in key.get(word[i],"") or second not in key.get(word[i+1],""):
                continue
            reached.add(i+2)
            if i+2 < len(word) and "N" in key.get(word[i+2],""):
                reached.add(i+3)
        if word and len(word) in reached:
            return True
    return False


def minimum(words, caps=CAPS, unordered=False, free_phase=True):
    pool, formula = IDPool(), WCNF()
    unique = sorted(set().union(*map(set, words)))
    def variable(*key):
        return pool.id(key)
    def bound(lits, k, conditions=(), exact=False):
        lits = list(lits)
        if k < 0 or (exact and k > len(lits)):
            formula.append([-c for c in conditions])
            return
        if not exact and k >= len(lits):
            return
        encode = CardEnc.equals if exact else CardEnc.atmost
        for clause in encode(lits=lits, bound=k, vpool=pool).clauses:
            formula.append([-c for c in conditions] + clause)
    def choices(sign, role):
        return [variable("key",sign,c) for c in CLASSES if role in c]
    for s in unique:
        bound([variable("key",s,c) for c in CLASSES], 1)
    for c,capacity in zip(CLASSES,caps,strict=True):
        bound([variable("key",s,c) for s in unique], capacity)
    for j,word in enumerate(words):
        good = variable("good",j)
        formula.append([good],weight=1)
        if unordered:
            sizes = []
            roles = {r:[] for r in "ABN"}
            for t,s in enumerate(word):
                used = []
                for r in roles:
                    v = variable("role",j,t,r)
                    formula.append([-v]+choices(s,r))
                    roles[r].append(v)
                    used.append(v)
                bound(used,1,(good,),exact=True)
            for p in range(1,len(word)//2+1):
                n = len(word)-2*p
                if n <= p:
                    trial = variable("pairs",j,p)
                    sizes.append(trial)
                    for r,k in zip("ABN",(p,p,n)):
                        bound(roles[r],k,(trial,),exact=True)
            formula.append([-good]+sizes)
            continue
        starts = []
        for direction in ("AB","BA") if free_phase else ("AB",):
            path = [variable("path",j,direction,i) for i in range(len(word)+1)]
            if not word:
                continue
            starts.append(path[0])
            for i in range(len(word)):
                alternatives = []
                for step in (2,3):
                    if i+step > len(word):
                        continue
                    edge = variable("edge",j,direction,i,step)
                    alternatives.append(edge)
                    for at,r in enumerate((direction+"N")[:step]):
                        formula.append([-edge]+choices(word[i+at],r))
                    formula.append([-edge,path[i+step]])
                formula.append([-path[i]]+alternatives)
        formula.append([-good]+starts)
    with RC2(formula,solver="g4") as opt:
        model = {v for v in opt.compute() if v>0}
        cost = opt.cost
    key = {s:c for s in unique for c in CLASSES if variable("key",s,c) in model}
    excluded = [i for i,w in enumerate(words) if not accepts(w,key,unordered,free_phase)]
    assert len(excluded)==cost
    assert all(Counter(key.values())[c] <= k for c,k in zip(CLASSES,caps))
    return dict(minimum=cost, excluded=excluded, key=key)


def brute(words,caps,unordered,free_phase):
    letters=sorted(set().union(*map(set,words)))
    best=len(words)
    for labels in product(("",)+CLASSES,repeat=len(letters)):
        n=Counter(labels)
        if any(n[c]>cap for c,cap in zip(CLASSES,caps)):
            continue
        key=dict(zip(letters,labels))
        best=min(best,sum(not accepts(w,key,unordered,free_phase) for w in words))
    return best
