"""Logical limits on anonymous margins. No row completions."""
import sys
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from itertools import product
import json

sys.path.insert(0,str(Path(__file__).resolve().parent))
import profile_weights as w
pp=w.pp


def labelcount(c,h):
    return sum(x for p,x in c.items() if p[0]==h)


def split_share(bank,mode,h):
    t,v=(w.buckets(bank,s,mode) for s in ('train','validation'))
    both=set(t)&set(v)
    def relative(c,keys):
        return {k:F(c[k].total(),sum(c[j].total() for j in keys)) for k in keys}
    def prop(c,k):
        return F(labelcount(c[k],h),c[k].total())
    def mean(c,keys):
        if not keys:
            return None
        return sum(x*prop(c,k) for k,x in relative(c,keys).items())
    whole=mean(v,set(v))-mean(t,set(t))
    if not both:
        return dict(whole=whole,overlap=None)
    def gap(keys):
        return mean(v,keys)-mean(t,keys)
    a,b=relative(t,both),relative(v,both)
    within=sum((a[k]+b[k])*(prop(v,k)-prop(t,k))/2 for k in both)
    reweight=sum((b[k]-a[k])*(prop(v,k)+prop(t,k))/2 for k in both)
    def residual(c):
        out=set(c)-both
        if not out:
            return F()
        return sum(relative(c,set(c))[k]*(prop(c,k)-mean(c,both)) for k in out)
    pp.pc.require(within+reweight==gap(both),'overlap')
    pp.pc.require(gap(both)+residual(v)-residual(t)==whole,'split shares')
    rates=[gap(both-{k}) for k in both] if len(both)>1 else []
    return dict(whole=whole,overlap=gap(both),
                common=sum(prop(v,k)-prop(t,k) for k in both)/len(both),
                within=within,weight=reweight,onlyV=residual(v),minusOnlyT=-residual(t),
                low=min(rates,default=None), high=max(rates,default=None))


def bands(bank):
    a,t,v=(bank[s] for s in pp.pc.SCOPES)
    freq=Counter()
    for k,c in a.items():
        hands={p[0] for p in c}
        pp.pc.require(len(hands)==1,'ambiguous H')
        tp=t.get(k,Counter()).total()
        vp=v.get(k,Counter()).total()
        freq[tp,vp,next(iter(hands))]+=1
    return freq


def increments(band,n):
    # How many same-split sheets with room for two represented groups
    # can contribute a second group of each label?
    possible={(0,0,0,0)}
    for j,h in enumerate(w.HAND):
        possible={r[:j]+(k,)+r[j+1:] for r in possible
                  for k in range(min(n-sum(r),band[h])+1)}
    return {r for r in possible if sum(r)==n}


def group_sets(freq):
    base=Counter()
    candidates=[Counter(),Counter()]
    for (u,v,h),n in freq.items():
        base[h]+=n*(1+int(u*v>0))
        if u*v==0 and u+v>=2:
            candidates[int(v>0)][h]+=n
    return {tuple(base[h]+i+j for h,i,j in zip(w.HAND,a,b))
            for a,b in product(increments(candidates[0],7),increments(candidates[1],2))}


def presence(s,units,missing,unseen=23,absent=8):
    # All eligible units, unconditional occurrence, no panel cap.
    n=units-missing
    assert 0<=s<=n and missing<=unseen+absent
    return dict(any=(s,min(units,s+unseen)),nonH=(n-s,min(units,n-s+unseen)),
                every=(max(0,s-(unseen+absent-missing)),s+min(unseen,missing)),
                compatible=(max(0,s-min(unseen,unseen+absent-missing)),s+min(unseen,missing)))


def decrease(buckets,extra):
    # With all additional panels non-focal, take the largest decreasing
    # marginal losses of original occupancy n at each dilution step.
    gains=sorted((F(n,(n+j)*(n+j+1)) for n,count in buckets.items()
                  for _ in range(count) for j in range(extra)),reverse=True)
    return sum(gains[:extra],F())


def bounds(freq):
    possibilities=group_sets(freq)
    assert all(sum(t)==67 for t in possibilities)
    result={}
    for i,h in enumerate(w.HAND):
        sizes=Counter()
        for (t,v,x),n in freq.items():
            if x==h:
                sizes[t+v]+=n
        s=sizes.total()
        gmin=min(k[i] for k in possibilities)
        gmax=max(k[i] for k in possibilities)
        low=presence(gmin,74,7)
        high=presence(gmax,74,7)
        result[h]=dict(sheets=presence(s,48,5),groups=(gmin,gmax),
                       eligible_groups={k:(low[k][0],high[k][1]) for k in low},
                       sheet_mean_outer=((s-decrease(sizes,26))/48,
                                         min(F(1),F(s+5+9,48))),
                       group_mean_outer=(F(max(0,gmin-12),74),F(gmax+7+8,74)))
    return result


def audit(bank):
    return dict(bounds=bounds(bands(bank)),
                split={l:{h:split_share(bank,l,h) for h in w.HAND} for l in pp.pc.LEVELS})


if __name__=='__main__':
    print(json.dumps(audit(pp.read()),default=str,indent=2))
