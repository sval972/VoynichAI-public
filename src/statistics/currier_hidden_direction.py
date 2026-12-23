"""Infer a persistent, unknown pair orientation at fixed binary allocation margins."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import combinations
from math import comb,exp,fsum,log,log1p
import json
import numpy as np
from src.statistics import currier_frame_swap as frames

PRIOR=np.log([.5,.25,.25])
LN2=log(2)
PANELS=frames.PANELS
parent=frames.parent
project=frames.project


def lse(values):
    top=max(values)
    return top+log(fsum(exp(x-top) for x in values))


def allocation(n,m,t,obs,odds,audit):
    lo=max(0,t-m)
    hi=min(n,t)
    assert lo<=obs<=hi and odds>0
    if audit:
        logs=[0.]
        for j in range(lo,hi):
            logs.append(logs[-1]+log((n-j)*(t-j))-log((j+1)*(m-t+j+1)))
    else:
        logs=[log(comb(n,j))+log(comb(m,t-j)) for j in range(lo,hi+1)]
    normal=lse(logs)
    a=log(odds)
    result=[0.]
    for sign in (1,-1):
        shifted=[v+sign*a*(j-lo) for j,v in zip(range(lo,hi+1),logs)]
        result.append(normal+sign*a*(obs-lo)-lse(shifted))
    return np.array(result)


def positions(local):
    count=Counter()
    for (cell,h),pairs in local.items():
        section,width,j,final=cell
        if pairs:count[width,j]+=len(pairs)
    return {w:min((j for length,j in count if length==w),key=lambda j:(-count[w,j],j)) for w,j in count}


def half(key):
    cell,(a,b)=key
    return sha256(json.dumps(["E2280",cell[1],cell[2],a,b],ensure_ascii=True,separators=(",",":")).encode()).digest()[0]%2


def group_pair(left,right,local,broad,choose,audit):
    evidence=[[],[]]
    counts=[0,0]
    for key in sorted(left.keys()&right.keys()):
        cell,h=key
        if choose.get(cell[1])!=cell[2]:continue
        a,b=left[key],right[key]
        total=a+b
        pair=sorted(total,key=lambda z:(-total[z],z))[:2]
        if len(pair)<2:continue
        x,y=sorted(pair)
        n,m=a[x]+a[y],b[x]+b[y]
        t=a[x]+b[x]
        if max(0,t-m)>=min(n,t):continue
        p,_=frames.probabilities(key,(x,y),local,broad)
        index=half(key)
        counts[index]+=1
        if 2*p==1:continue
        evidence[index].append(allocation(n,m,t,a[x],float(p/(1-p)),audit))
    added=[np.sum(vals,axis=0) if vals else np.zeros(3) for vals in evidence]
    d,c=added
    ld=lse(PRIOR+d)
    lc=lse(PRIOR+c)
    forecast=lse(PRIOR+d+c)-ld
    redraw=fsum(lse(PRIOR+v) for v in evidence[1])
    posterior=np.exp(PRIOR+d-ld)
    assert abs(sum(posterior)-1)<1e-10
    return dict(variable=[len(v) for v in evidence],movable=counts,
                gain_bits=[round(v/LN2,8) for v in (forecast,forecast-redraw,forecast-lc)],
                discovery_posterior=[round(v,12) for v in posterior])


def pool(table,group):
    result=defaultdict(Counter)
    labels=[]
    for s in "AB":
        if (group,s) in table:
            labels.append(s)
            for key,counts in table[group,s].items():result[key].update(counts)
    return result,labels[0] if len(labels)==1 else "MIXED"


def run(table,folds,audit,checkpoint):
    rows=[]
    for fold in sorted(set(folds.values())):
        local,broad=frames.fit_tables(table,folds,fold)
        choose=positions(local)
        groups={g:pool(table,g) for g in sorted({g for g,s in table if folds[g]==fold})}
        part=[]
        for a,b in combinations(groups,2):
            left,sa=groups[a]
            right,sb=groups[b]
            result=group_pair(left,right,local,broad,choose,audit)
            truth="mixed" if "MIXED" in (sa,sb) else "same" if sa==sb else sa+sb
            part.append(dict(a=a,b=b,fold=fold,truth=truth,**result))
        checkpoint(fold,dict(chosen=choose,comparisons=part))
        rows.extend(part)
    return rows


def evaluate(rows,seed):
    use=[r for r in rows if min(r["variable"])>=2]
    if not use:return dict(status="INSUFFICIENT_SUPPORT",pairs=0,tested_pairs=len(rows))
    gs=sorted({r[k] for r in use for k in ("a","b")})
    folds=sorted({r["fold"] for r in use})
    ia=np.array([gs.index(r["a"]) for r in use])
    ib=np.array([gs.index(r["b"]) for r in use])
    fa=np.array([r["fold"] for r in use])
    x=np.array([r["gain_bits"] for r in use])/np.array([r["variable"][1] for r in use])[:,None]
    def credit(d):
        return 1. if d>1e-10 else 0. if d< -1e-10 else .5
    scores=[]
    for r in use:
        same,ab,ba=r["discovery_posterior"]
        truth=r["truth"]
        scores.append([credit(ab-ba if truth=="AB" else ba-ab),credit(same-ab-ba),credit(ab+ba-same)])
    credit_arr=np.array(scores)
    opp=np.array([r["truth"] in ("AB","BA") for r in use])
    same=np.array([r["truth"]=="same" for r in use])
    def average(weights):
        gains=weights@x/weights.sum()
        o=weights*opp
        s=weights*same
        if min(o.sum(),s.sum())==0:return [*gains,np.nan,np.nan]
        direction=o@credit_arr[:,0]/o.sum()
        balanced=(s@credit_arr[:,1]/s.sum()+o@credit_arr[:,2]/o.sum())/2
        return [*gains,direction,balanced]
    full=average(np.ones(len(use)))
    cases=[full]
    for mask in [*((ia!=i)&(ib!=i) for i in range(len(gs))),*(fa!=f for f in folds)]:
        if any(mask):cases.append(average(mask.astype(int)))
    rng=np.random.default_rng(seed)
    draws=[]
    for _ in range(2000):
        w=np.bincount(rng.integers(len(gs),size=len(gs)),minlength=len(gs))
        z=w[ia]*w[ib]
        if z.sum():draws.append(average(z))
    if not draws:return dict(status="INSUFFICIENT_SUPPORT",pairs=len(use))
    low=[]
    ci=[]
    for i in range(5):
        obs=[r[i] for r in cases if np.isfinite(r[i])]
        sampled=[r[i] for r in draws if np.isfinite(r[i])]
        low.append(float(min(obs)) if obs else None)
        ci.append(np.quantile(sampled,[.025,.975]).tolist() if sampled else [None,None])
    groups_A={r["a"] if r["truth"]=="AB" else r["b"] for r in use if r["truth"] in ("AB","BA")}
    groups_B={r["b"] if r["truth"]=="AB" else r["a"] for r in use if r["truth"] in ("AB","BA")}
    questions=sum(r["variable"][1] for r in use)
    enough=len(use)>=20 and len(folds)>=4 and questions>=100 and len(draws)>=1900
    forecast=bool(enough and all(low[i]>.02 and ci[i][0]>0 for i in range(3)))
    coverage=min(opp.sum(),same.sum())>=8 and min(len(groups_A),len(groups_B))>=8
    identified=bool(coverage and all(np.isfinite(r[3:]).all() for r in map(np.asarray,cases)) and
                    full[3]>.6 and low[3]>.5 and ci[3][0]>.5 and low[4]>.55 and ci[4][0]>.5)
    status="INSUFFICIENT_SUPPORT" if not enough else ("PREDICTIVE_AND_LABELED" if identified else "PREDICTIVE_ONLY") if forecast else "LABEL_ONLY" if identified else "UNRESOLVED"
    return dict(status=status,pairs=len(use),tested_pairs=len(rows),informative_frames=questions,groups=len(gs),
                folds=folds,same_pairs=int(same.sum()),opposite_pairs=int(opp.sum()),labeled_groups=[len(groups_A),len(groups_B)],
                means=[float(x) if np.isfinite(x) else None for x in full],omission_minimum=low,interval=ci,
                forecast_pass=forecast,label_pass=identified)
