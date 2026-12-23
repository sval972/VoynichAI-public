"""Canonical closed-word loops and exact group-reversal reference."""
from collections import Counter
from hashlib import sha256
from itertools import product
from math import exp,fsum,log
from tools import E1500_math as old
logsum=old.profile.prior.logsum


def edge(a,b):return (a>>1)*(b&1)-(a&1)*(b>>1)


def selection(states,digests):
    counts=Counter(states);candidates=[i for i,n in counts.items() if n>=2]
    if not candidates:return None,[],[]
    anchor=min(candidates,key=lambda i:(-counts[i],digests[i]));locations=[i for i,w in enumerate(states) if w==anchor];pairs=list(zip(locations,locations[1:]));return anchor,[list(p) for p in pairs if p[1]-p[0]>=3],[list(p) for p in pairs if p[1]-p[0]<3]


def reverse(states,spans):
    out=list(states)
    for a,b in spans:assert out[a]==out[b];out[a+1:b]=out[a+1:b][::-1]
    return out


def current(states,a,b,flags):
    assert states[a]==states[b];return sum(edge(flags[states[i]],flags[states[i+1]]) for i in range(a,b))


def flip_distribution(weights,audit,cap=100000):
    if audit:
        out=[1];offset=0
        for value in weights:
            c=abs(value);after=[0]*(len(out)+2*c);assert len(after)<=cap,'SIGN_SUPPORT_CAP'
            for i,n in enumerate(out):
                if n:after[i]+=n;after[i+2*c]+=n
            offset+=c;out=after
        result={i-offset:n for i,n in enumerate(out) if n}
    else:
        result={0:1}
        for value in weights:
            after=Counter()
            for s,n in result.items():after[s+value]+=n;after[s-value]+=n
            assert len(after)<=cap,'SIGN_SUPPORT_CAP';result=dict(after)
    assert sum(result.values())==2**len(weights);return dict(sorted(result.items()))


def full_factors(states,flags,F):return fsum(log(F[flags[a]>>1][flags[b]&1]) for a,b in zip(states,states[1:]))


def forecast(states,a,b,flags,Fs,W,audit):
    altered=reverse(states,[(a,b)]);C=current(states,a,b,flags)
    if states==altered:return dict(log_probability=0.,null_log_probability=0.,gain_bits=0.,palindromic=True,analytic_direct_error=0.)
    original=[w+full_factors(states,flags,F) for w,F in zip(W,Fs,strict=True)];coefficients=[log(F[1][1])+log(F[0][0])-log(F[1][0])-log(F[0][1]) for F in Fs]
    analytic=[x-d*C for x,d in zip(original,coefficients,strict=True)]
    direct=[w+full_factors(altered,flags,F) for w,F in zip(W,Fs,strict=True)];error=max(abs(x-y) for x,y in zip(analytic,direct,strict=True));assert error<=1e-9
    other=direct if audit else analytic;actual=logsum(original);p=actual-logsum([actual,logsum(other)]);assert p<=1e-10
    return dict(log_probability=p,null_log_probability=-log(2),gain_bits=(p+log(2))/log(2),palindromic=False,analytic_direct_error=error)


def selfcheck(audit):
    B=[.4,.3,.2,.1];T=[[.2*min(1,B[j]/B[i]) if i!=j else 0. for j in range(4)] for i in range(4)]
    for i in range(4):T[i][i]=1-fsum(T[i])
    flags=[0,2,3,1];digests=[sha256(str(i).encode()).hexdigest() for i in range(4)];mu=[.7,.1,.15,.05];end=[.3,.9,.2,.8];checked=0
    def density(ws):
        p=mu[ws[0]]*end[ws[-1]]
        for x,y in zip(ws,ws[1:]):p*=T[x][y]
        return p
    for n in range(4,7):
        for ws in product(range(4),repeat=n):
            ws=list(ws);anchor,spans,short=selection(ws,digests)
            for a,b in spans:
                changed=reverse(ws,[(a,b)]);assert selection(changed,digests)==(anchor,spans,short)
                assert Counter(ws)==Counter(changed) and ws[0]==changed[0] and ws[-1]==changed[-1]
                assert reverse(changed,[(a,b)])==ws and current(changed,a,b,flags)==-current(ws,a,b,flags)
                assert abs(density(changed)/density(ws)-1)<1e-12;checked+=1
    assert checked>100
    ws=[0,1,2,0,2,1,0];_,spans,_=selection(ws,digests);assert len(spans)==2 and reverse(reverse(ws,[spans[0]]),[spans[1]])==reverse(reverse(ws,[spans[1]]),[spans[0]])
    for weights in ([],[0],[1,2,-1,0],[3,-2,4]):
        direct=Counter(sum(s*w for s,w in zip(signs,weights,strict=True)) for signs in product((-1,1),repeat=len(weights)))
        assert flip_distribution(weights,audit)==flip_distribution(weights,not audit)==dict(sorted(direct.items()))
    try:flip_distribution([5],audit,cap=1)
    except AssertionError:pass
    else:raise AssertionError('sign support cap accepted')
    import numpy as np
    weights=[B,[.1,.2,.4,.3]];Fs=[]
    for b in weights:
        py=np.array([sum(b[i] for i,f in enumerate(flags) if f>>1==y) for y in (0,1)]);pq=np.array([sum(b[i] for i,f in enumerate(flags) if f&1==q) for q in (0,1)]);Fs.append(old.fit([[24,3],[4,30]],py,pq,audit)[1].tolist())
    ws=[0,1,2,0,3];W=[log(p)+fsum(log(b[w]) for w in ws) for p,b in zip((.4,.6),weights,strict=True)]
    x=forecast(ws,0,3,flags,Fs,W,audit);y=forecast(reverse(ws,[(0,3)]),0,3,flags,Fs,W,not audit)
    assert current(ws,0,3,flags)==1 and x['gain_bits']>0 and abs(exp(x['log_probability'])+exp(y['log_probability'])-1)<1e-12
    return dict(arbitrary_start_end_reversible_paths=True,canonical_bag_anchor=True,selection_involution_commutation=True,
                actual_edge_current_sign=True,exact_groupflip_exhaustive=True,negative_zero_ties=True,sign_cap_refusal=True,
                directed_cycle_identity=True,proper_mixture_forecast=True,positive_directed_control=True)
