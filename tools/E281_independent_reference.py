"""Exhaustive word paths, independent of every producer statistic kernel."""
from collections import defaultdict
from fractions import Fraction as F
from math import exp, log

def enumerate_paths(word, units, weights):
    out = {}; count = 0
    stack = [(0,'',F(1),(),())]
    while stack:
        i,raw,p,masks,choices = stack.pop()
        if i == len(word):
            if raw not in out: out[raw] = [F(),defaultdict(F),defaultdict(F)]
            q,mm,cc = out[raw]; out[raw][0] += p; count += 1
            for mask in masks: mm[mask] += p
            for choice in choices: cc[choice] += p
            continue
        active = tuple(k for k in range(len(units)*2) if i+(k%2+1)<=len(word))
        denominator = 1 + sum(weights[k] for k in active)
        stack.append((i+1,raw+word[i],p/denominator,masks+(active,),choices))
        for k in active:
            stack.append((i+k%2+1,raw+units[k//2],p*weights[k]/denominator,masks+(active,),choices+(k,)))
    return out,count

def mixture(prior, refs, raw):
    z = sum((p*refs[w][raw][0] for w,p in prior if raw in refs[w]),F())
    mm,cc = defaultdict(F),defaultdict(F); posterior,conditional = {},{}
    for word,p in prior:
        if raw not in refs[word]: continue
        q,m,c = refs[word][raw]; posterior[word] = p*q/z; conditional[word] = q
        for mask,n in m.items(): mm[mask] += p*n/z
        for k,n in c.items(): cc[k] += p*n/z
    return z,posterior,conditional,dict(mm),[cc[k] for k in range(4)]

def expectation(prior, counts, units, theta):
    refs = {w:enumerate_paths(w,units,[exp(t) for t in theta])[0] for w,p in prior}
    ll = 0.; mm = defaultdict(float); cc = [0.]*4; records = {}
    for raw,n in counts.items():
        z,post,q,m,c = mixture(prior,refs,raw); ll += float(n)*log(float(z))
        for mask,total in m.items(): mm[mask] += float(n)*float(total)
        for k,total in enumerate(c): cc[k] += float(n)*float(total)
        records[raw] = (z,post,q,m,c)
    return ll,ll-sum(t*t for t in theta)/2,dict(mm),cc,records
