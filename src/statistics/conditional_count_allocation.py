"""Conditional Poisson allocation diagnostic; exact statistics, integer draws."""
from fractions import Fraction as F
from collections import Counter
import numpy as np

def groups(rows):
    gg={}
    for r in sorted(rows,key=lambda r:r['source_index']):gg.setdefault(r['group'],[]).append(r)
    out=[]
    for g,rr in sorted(gg.items()):
        assert len({r['fold'] for r in rr})==1
        xs=[r['K']-3 for r in rr];assert all(type(x)is int and 0<=x<=61 for x in xs)
        out.append(dict(group=g,rows=rr,N=len(rr),S=sum(xs),observed=xs,nondegenerate=len(rr)>1 and sum(xs)>0))
    return out

def support(gs):
    n=sum(g['nondegenerate'] for g in gs);lines=sum(g['N'] for g in gs if g['nondegenerate'])
    return dict(groups=len(gs),nondegenerate_groups=n,nondegenerate_lines=lines,degenerate_groups=[g['group'] for g in gs if not g['nondegenerate']],ready=n>=20 and lines>=200)

def residual(xs,oracle=False):
    n=len(xs);s=sum(xs)
    if n==1 or s==0:return F(0)
    if oracle:
        mean=F(s,n);centered=sum((F(x)-mean)**2 for x in xs)
        return centered/(F(s)*(n-1)/n)-1
    return F(n*sum(x*x for x in xs)-s*s,s*(n-1))-1

def statistic(vectors,oracle=False):
    assert vectors
    return sum((residual(x,oracle) for x in vectors),F(0))/len(vectors)

def draw(N,S,rng,oracle=False,cap=61,attempt_cap=10000):
    assert N>=1 and 0<=S<=N*cap
    if N==1 or S==0:return [S] if N==1 else [0]*N,[]
    rejected=[]
    for attempt in range(1,attempt_cap+1):
        labels=rng.integers(0,N,size=S)
        if oracle:
            counts=Counter(map(int,labels));xs=[counts[i] for i in range(N)]
        else:xs=list(map(int,np.bincount(labels,minlength=N)))
        assert len(xs)==N and sum(xs)==S
        if max(xs)<=cap:return xs,rejected
        rejected.append(xs)
    raise RuntimeError('Conditional proposal cap; original rejected vectors='+repr(rejected))

def quantile(values,p):
    ordered=sorted(values);x=(len(ordered)-1)*p;lo=x.numerator//x.denominator;a=x-lo
    return ordered[lo] if a==0 else ordered[lo]*(1-a)+ordered[lo+1]*a

def compare(observed,references):
    low=quantile(references,F(1,40));med=quantile(references,F(1,2));high=quantile(references,F(39,40))
    flag='UNDER' if observed<low and med-observed>=F(1,5) else 'OVER' if observed>high and observed-med>=F(1,5) else 'NOT_FLAGGED'
    return dict(observed=str(observed),median=str(med),lower=str(low),upper=str(high),gap=str(observed-med),observed_float=float(observed),median_float=float(med),lower_float=float(low),upper_float=float(high),gap_float=float(observed-med),flag=flag)

def run(gs,seed,oracle=False,reps=1999,budget=lambda:None):
    rng=np.random.Generator(np.random.PCG64(seed));observed=statistic([g['observed'] for g in gs],oracle);cohorts=[];scores=[]
    for rep in range(reps):
        accepted=[];rejects=[]
        for g in gs:
            xs,failed=draw(g['N'],g['S'],rng,oracle);accepted.append(xs)
            if failed:rejects.append(dict(group=g['group'],vectors=failed))
        t=statistic(accepted,oracle);scores.append(t);cohorts.append(dict(counts=accepted,rejected=rejects,T=str(t)));budget()
    return dict(groups=gs,observed_group_residuals=[str(residual(g['observed'],oracle)) for g in gs],cohorts=cohorts,comparison=compare(observed,scores),final_rng=rng.bit_generator.state)

def decision(results):
    flags=[r['comparison']['flag'] for r in results.values()]
    return 'SAME_DIRECTION_ALLOCATION_MISMATCH' if len(flags)==2 and flags[0]==flags[1] and flags[0] in ('UNDER','OVER') else 'NO_SAME_DIRECTION_ALLOCATION_MISMATCH'
