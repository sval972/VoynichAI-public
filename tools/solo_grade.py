"""Scoring uses sealed forecasts. Exact nested weighting."""
import sys
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
import math,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from solo_limits import mean,whole,power
import solo_frame as a
def value(L):
    by=defaultdict(list)
    for d,v in L:by[d.sheet].append(v)
    return mean(mean(v)/2 for v in by.values())
def stat(L):
    return [len(L),len({d.sheet for d,v in L}),sum(v==1 for d,v in L),float(value(L)) if L else None]
def omissions(L,detail):
    out={}
    for k,fn in [('sheet',lambda d:d.sheet),('gathering',lambda d:a.q(d.sheet)),('shape',lambda d:a.shape(d.pair[0])),('pair',lambda d:d.pair)]:
        groups=sorted(set(fn(d) for d,v in L))
        deleted=[value([(d,v) for d,v in L if fn(d)!=g]) for g in groups]
        out[k]=[float(v) if v!=None else None for v in deleted] if detail else (float(min(deleted)) if deleted and None not in deleted else None)
    return out
def distribution(E,P,Y):
    votes=[(d,[1+y*j for j in p[0]]) for d,p,y in zip(E,P,Y,strict=True) if p!=None]
    n=Counter(d.sheet for d,v in votes)
    k=math.lcm(*n.values())
    numer=[0]*len(votes[0][1])
    ties=[0]*len(numer)
    for d,v in votes:
        w=k//n[d.sheet]
        for i,t in enumerate(v):
            numer[i]+=t*w
            ties[i]+=t==1
    return [F(x,2*k*len(n)) for x in numer],ties
def points(E,P,Y,absent=False):
    return [(d,1+((p[0][0]*y) if p!=None else 0)) for d,p,y in zip(E,P,Y,strict=True) if absent or p!=None]
def assess(E,T,Y,detail):
    L=points(E,T['full'],Y)
    data=dict(primary=stat(L))
    if not L:return data,L
    scores,ties=distribution(E,T['full'],Y)
    assert scores[0]==value(L) and ties[0]==data['primary'][2] and len(scores)==200
    O=omissions(L,detail)
    V=[s for vals in O.values() for s in vals] if detail else list(O.values())
    R=points([d for d in E if a.q(d.sheet)!='q20'],T['reduced'],[y for y,d in zip(Y,E) if a.q(d.sheet)!='q20'])
    beats=sum(x<scores[0] for x in scores[1:])
    checks=dict(credit=scores[0]>=F(14,25),disrupted=beats>=190,stable=bool(V) and all(v!=None and v>.5 for v in V),
                reduced=len({d.sheet for d,v in R})>=10 and value(R)>F(1,2))
    data.update(reduced=stat(R),beats=beats,checks=checks,passed=all(checks.values()),omissions=O,
                disrupt=[float(x)-.5 for x in scores[1:]],ties=ties[1:],movement=T['movement'])
    if detail:
        groups=dict(adjacent=lambda d:d.slots[1]==d.slots[0]+1,separated=lambda d:d.slots[1]>d.slots[0]+1,
                    masked=lambda d:d.rule!='strict',holes=lambda d:d.rule=='uncertain',
                    train=lambda d:d.label=='train',validation=lambda d:d.label=='validation')
        by={k:stat([(d,v) for d,v in L if fn(d)]) for k,fn in groups.items()}
        by['absent_half']=stat(points(E,T['full'],Y,True))
        by['same_n']=stat(points(E,T['same'],Y))
        by['strict']=stat(points([d for d in E if d.rule=='strict'],T['strict'],[y for y,d in zip(Y,E) if d.rule=='strict']))
        by['sole_source']=stat([(d,1+y*p[0][0]) for d,p,y in zip(E,T['full'],Y) if p!=None and len(p[1])==1])
        vals=[float(value([(d,v) for d,v in L if d.sheet==h])) for h in sorted({d.sheet for d,v in L})]
        data.update(diagnostic=by,bootstrap=np.quantile(np.random.default_rng(2426).choice(vals,(4000,len(vals))).mean(axis=1),[.025,.975]).tolist(),
                    source=influence(E,T['full']))
    return data,L
def influence(E,P):
    def s(x):return int(x>0)-int(x<0)
    out=Counter()
    stats=[]
    for d,p in zip(E,P):
        if p==None:out['unsupported']+=1;continue
        v=list(map(F,p[1].values()))
        z=sum(v)
        assert p[0][0]==s(z)
        if z==0:out['initial_tie']+=1
        if len(v)==1:
            out['to_unsupported']+=1
            if not z:out['tie_to_unsupported']+=1
            stats.append(None)
            continue
        l,r=(z-max(v))/(len(v)-1),(z-min(v))/(len(v)-1)
        vals=[mean(v[:i]+v[i+1:]) for i in range(len(v))]
        assert min(vals)==l and max(vals)==r
        out['can_flip']+=any(w*z<0 for w in vals)
        out['can_tie']+=z!=0 and 0 in vals
        out['can_break_tie']+=not z and any(vals)
        stats.append([str(l),str(r)])
    return dict(summary=out,extrema=stats)
def both(A,E,T,Y,detail):
    data={};L=[]
    for j,w in enumerate(a.V):
        data[w],t=assess(E[j],T[j],Y[j],detail)
        L.append(t)
    if not all(L):return data
    lo,hi=whole(A,L)
    data['range']=[lo,hi]
    data['joint']=all(data[k]['passed'] for k in a.V)
    data['robust']=lo!=None and F(lo['value'])>F(1,2)
    if detail:
        u,v=[{d.event:(d,t) for d,t in lines} for lines in L]
        common=u.keys()&v.keys()
        rows=set(d.row for d,t in L[0])&set(d.row for d,t in L[1])
        data['common']=[stat([t[k] for k in sorted(common)]) for t in [u,v]]
        data['addresses']=[stat([(d,t) for d,t in lines if d.row in rows]) for lines in L]
        by=[{d.event:(y,p[0][0]) for d,p,y in zip(e,t['full'],g) if p!=None} for e,t,g in zip(E,T,Y)]
        data['agree']=dict(n=len(common),truth=sum(by[0][k][0]==by[1][k][0] for k in common),
                           vote=sum(by[0][k][1]==by[1][k][1] for k in common))
    return data
