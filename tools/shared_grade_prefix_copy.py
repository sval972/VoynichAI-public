"""Forward likelihood conditional on each line's first two signs."""
from itertools import permutations, product
import json
from math import exp,log,perm
from pathlib import Path
from random import Random
from time import process_time

import numpy as np
from tools.practice_fourgram_order import c,models,PINS,sha256

BASE=Path("results/preparation/phase1/actual_line_geometry")
TOL=1e-10


def copy_log(donor,lines,alphabet=26):
    donor=np.asarray(donor)
    n=len(donor)
    match=.98
    other=.02/(alphabet-1)
    emissions=np.where(np.arange(alphabet)[:,None]==donor,match,other)
    total=0.
    for line in lines:
        prob=np.full(n,1/n)
        for j,y in enumerate(line):
            if j:
                # The last offset necessarily restarts. All others restart with 1/8.
                restart=(.125+.875*prob[-1])/n
                following=np.full(n,restart)
                following[1:]+=.875*prob[:-1]
                prob=following
            weighted=prob*emissions[y]
            z=weighted.sum()
            prob=weighted/z
            if j>=2:total+=log(z)
    return total


def reference_log(lines,key,seen,model):
    size=len(key)
    missing=sorted(set(np.concatenate(lines))-set(seen))
    spare=sorted(set(range(size))-{key[i] for i in seen})
    nk=perm(len(spare),len(missing))
    if nk>100000:raise RuntimeError("shared key completion cap")
    tri,four=model;values=[]
    for images in permutations(spare,len(missing)):
        k=np.array(key)
        for a,b in zip(missing,images):k[a]=b
        v=0.
        for line in lines:
            s=k[line]
            v+=tri[tuple(s[:3])]
            v+=four[s[:-3],s[1:-2],s[2:-1],s[3:]].sum()
        values.append(v)
    return float(np.logaddexp.reduce(values)-log(nk)),nk


def copied(rng,donor,widths,alphabet):
    lines=[]
    for n in widths:
        at=rng.randrange(len(donor));line=[]
        for j in range(n):
            if j:
                if at==len(donor)-1 or rng.random()<.125:at=rng.randrange(len(donor))
                else:at+=1
            x=donor[at]
            if rng.random()<.02:
                y=rng.randrange(alphabet-1)
                x=y+(y>=x)
            line.append(x)
        lines.append(np.array(line))
    return lines


def fixtures():
    donor=[1,1,0];alphabet=3;n=len(donor)
    def brute(line):
        mass=0
        for offsets in product(range(n),repeat=len(line)):
            p=1/n
            for j,(a,y) in enumerate(zip(offsets,line)):
                if j:
                    b=offsets[j-1]
                    p*=1/n if b==n-1 else .125/n+.875*(a==b+1)
                p*=.98 if y==donor[a] else .02/(alphabet-1)
            mass+=p
        return mass
    for a,b in product(range(alphabet),repeat=2):
        total=0.
        for x,y in product(range(alphabet),repeat=2):
            v=[a,b,x,y]
            actual=exp(copy_log(donor,[v],alphabet))
            assert abs(actual-brute(v)/brute(v[:2]))<1e-13
            total+=actual
        assert abs(total-1)<1e-13
    lines=[np.array([1,0,2]),np.array([2,1,0,1])]
    assert abs(copy_log(donor,lines,3)-sum(copy_log(donor,[l],3) for l in lines))<1e-13
    m=models([np.array(donor*4)],3)
    val,nk=reference_log(lines,[0,1,2],[0],m)
    def scalar(k):
        m3,m4=map(np.exp,m)
        a,b,c=map(k.__getitem__,lines[0]);d,e,f,g=map(k.__getitem__,lines[1])
        return m3[a,b,c]*m3[d,e,f]*m4[d,e,f,g]
    assert nk==2 and abs(exp(val)-sum(map(scalar,((0,1,2),(0,2,1))))/2)<1e-14


def main():
    started=process_time();fixtures()
    plan=json.loads((BASE/"shared_grade_layout.json").read_bytes())["plan"]["grade"]
    pins={**PINS,**{k:p for k,p in c.load(c.OUT/"practice.json")["sealed"].items() if k in ("calls","locks")}}
    data={}
    for n,p in pins.items():
        blob=(c.BOX/(n+".json")).read_bytes()
        assert sha256(blob).hexdigest()==p
        data[n]=json.loads(blob)
    refs={k:models([c.array(s) for t in ts[:12] for s in t]) for k,ts in data["reference"].items()}
    summaries={}
    for witness,ix in (("IT",2),("ZL",3)):
        widths=[r[ix] for r in plan]
        for author,m in (("Guizot","F"),("Sallust","L")):
            rows=[]
            for i in range(4):
                h=c.key(["query",author,i,"full"])[:24]
                lock=data["locks"][h];prefix=data["prefix"][h][1]
                assert data["calls"][h][0]==m and len(prefix)==480
                real=np.split(np.array(data["second"][h]),np.cumsum(widths)[:-1])
                rng=Random(f"visible-donor-reuse-v1/{witness}/{author}/{i}")
                ds=[];ns=[];raw=None
                for j in range(101):
                    if process_time()-started>180:raise RuntimeError("CPU cap")
                    lines=real if j==0 else copied(rng,prefix,widths,26)
                    assert list(map(len,lines))==widths
                    a,n=reference_log(lines,lock["options"][m][0][0],lock["seen"],refs[m])
                    b=copy_log(prefix,lines)
                    if not j:raw=dict(external=a,copy=b,advantage=a-b)
                    else:ds.append(b-a)
                    ns.append(n)
                rows.append(dict(authentic=raw,copy_wins=sum(d>TOL for d in ds),ties=sum(abs(d)<=TOL for d in ds),
                                 copy_minus_external=ds,max_completions=max(ns)))
            gains=[r["authentic"]["advantage"] for r in rows]
            totals=[sum(gains),*(sum(gains)-v for v in gains)]
            summaries[witness+"/"+author]=dict(rows=rows,full_and_omissions=totals,
                passed=min(totals)>TOL and all(r["copy_wins"]>=95 for r in rows))
    with (BASE/"prefix_copy_practice.json").open("x") as f:
        json.dump(dict(cases=summaries,cpu=process_time()-started),f,indent=1)
    print([(k,v["passed"],[r["copy_wins"] for r in v["rows"]]) for k,v in summaries.items()])

if __name__=="__main__":main()
