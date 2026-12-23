"""Recombine full words while preserving every adjacent sign pair at each position."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import pairwise
import numpy as np
from src.statistics.rendered_sign_order import READINGS, observations

DRAWS=511


def external_vocabulary(books,folds,fold):
    keys=set.intersection(*(set(books[v]) for v in READINGS))
    return {t for k in keys if folds[k[0]]!=fold and len({len(books[v][k]) for v in READINGS})==1
            for t in zip(*(books[v][k] for v in READINGS))}


def margins(rows):
    return [Counter((w[j],w[j+1]) for w in rows) for j in range(len(rows[0])-1)]


def expected_hits(rows, known):
    first=Counter(w[0] for w in rows)
    edges=margins(rows)
    totals=[Counter(w[i] for w in rows) for i in range(len(edges))]
    total=Fraction()
    for w in known:
        if len(w)!=len(rows[0]) or w[0] not in first:continue
        p=Fraction(first[w[0]])
        for i,(a,b) in enumerate(pairwise(w)):
            if (a,b) not in edges[i]:
                p=0
                break
            p*=Fraction(edges[i][a,b],totals[i][a])
        total+=p
    return total


def exchangeable(rows):
    for k in range(1,len(rows[0])-1):
        sides=defaultdict(lambda:(set(),set()))
        for w in rows:
            left,right=sides[w[k]]
            left.add(w[:k])
            right.add(w[k+1:])
        if any(len(left)>1 and len(right)>1 for left,right in sides.values()):
            return True
    return False


def tally(words,known):
    return sum(w in known for w in words),len(words)-len(set(words))


def simulate(rows,known,rng,audit,draws):
    n=len(rows)
    fixed=tally(rows,known)
    if not exchangeable(rows):
        return np.tile(fixed,(draws,1)),False
    ids=np.broadcast_to(np.arange(n),(draws,n)).copy()
    text=np.tile(np.array([w[:2] for w in rows],dtype=object),(draws,1))
    for k in range(1,len(rows[0])-1):
        by=defaultdict(list)
        for i,w in enumerate(rows):
            by[w[k]].append(i)
        routing=np.broadcast_to(np.arange(n),(draws,n)).copy()
        for slots in by.values():
            if len(slots)>1:
                routing[:,slots]=rng.permuted(np.tile(slots,(draws,1)),axis=1)
        ids=np.take_along_axis(routing,ids,axis=1)
        text+=np.array([w[k+1] for w in rows],dtype=object)[ids]
    if audit:
        for i in (0,draws//2,draws-1):
            assert margins(text[i])==margins(rows)
    return np.array([tally(row,known) for row in text]),True


def group(cells,lexicon,seed,audit,draws=DRAWS):
    render={c[0]:c for w in cells for c in w}
    strata=defaultdict(list)
    for w in cells:
        shape=tuple(tuple(map(len,c)) for c in w)
        strata[shape].append("".join(c[0] for c in w))
    allowed=defaultdict(set)
    for original in lexicon:
        w=original[0]
        if all(c in render for c in w):
            tokens=[render[c] for c in w]
            if tuple("".join(row) for row in zip(*tokens))==original:
                key=tuple(tuple(map(len,c)) for c in tokens)
                if key in strata:allowed[key].add(w)
    rng=np.random.default_rng(seed)
    null=np.zeros((draws,2),dtype=int)
    observed=np.zeros(2,dtype=int)
    exact=Fraction()
    changeable=0
    for shape,rows in sorted(strata.items()):
        known=allowed[shape]
        fraction=expected_hits(rows,known)
        draw,variable=simulate(rows,known,rng,audit,draws)
        actual=tally(rows,known)
        if not variable:
            assert fraction==actual[0]
        null+=draw
        observed+=actual
        exact+=fraction
        if variable:changeable+=len(rows)
    return dict(words=len(cells),changeable=changeable,observed=observed.tolist(),expected=str(exact),null=null.tolist())


def assess(groups):
    varied=[r for r in groups.values() if r["changeable"]]
    allrows=list(groups.values())
    out=dict(words=sum(r["words"] for r in allrows),groups=len(varied),
             changeable=sum(r["changeable"] for r in allrows),observed=np.sum([r["observed"] for r in allrows],axis=0).tolist() if allrows else [0,0],
             expected_hits=str(sum(Fraction(r["expected"]) for r in allrows)),
             expected_repeat=float(sum(np.mean(np.array(r["null"])[:,1]) for r in allrows)))
    if not varied:
        return dict(**out,passes=[False,False])
    obs=[]
    simulated=[]
    for r in varied:
        null=np.array(r["null"])
        means=np.array([float(Fraction(r["expected"])),null[:,1].mean()])
        obs.append((r["observed"]-means)/r["words"])
        simulated.append((null-means)/r["words"])
    a=np.array(obs)
    effect=a.mean(axis=0)
    low=np.minimum(effect,((a.sum(axis=0)-a)/(len(a)-1)).min(axis=0)) if len(a)>1 else effect
    variations=np.mean(simulated,axis=0)
    tails=(1+(variations>=effect-1e-12).sum(axis=0))/(1+len(variations))
    return dict(**out,effect=effect.tolist(),least=low.tolist(),upper_p=tails.tolist(),
                passes=[bool(len(varied)>=8 and out["changeable"]>=100 and l>t and p<=.025)
                        for l,t,p in zip(low,(.03,.02),tails)])
