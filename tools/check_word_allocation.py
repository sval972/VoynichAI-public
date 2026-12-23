"""Planted whole-word allocation mechanisms and independent finite enumeration."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from random import Random
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import word_allocation as study


def teachers(groups, num_records, slots, truth):
    rng=Random(2252001)
    rows=defaultdict(list)
    # The two parallel four-word paths share all allowed boundary letters within a length.
    left=["pax","paax","paaax","paaaax"]
    right=["pbx","pbbx","pbbbx","pbbbbx"]
    kinds=[0,0,0,1,1,2,2,2,3]
    for k in range((num_records+1)//2):
        gi=k%groups
        g=f"g{gi:02}"
        kind=kinds[(k//groups + gi)%len(kinds)]
        x=kind if kind<3 else 0
        y=x+1 if kind<3 else 0
        pref=(truth=="diffuse" and kind<3) or (truth=="family" and kind in (0,2)) or (truth=="repeat" and kind==3)
        stick=rng.random() < (.95 if pref else .5)
        for t in range(2):
            index=k*2+t
            if index>=num_records:break
            width=slots//num_records+int(index<slots%num_records)
            focal=(left,right)[t][x]
            anchor=(left,right)[t if stick else 1-t][y]
            # Neutral common padding preserves full size and noninitial role matching.
            pad=tuple("z"+"h"*(i+2)+"z" for i in range(width-2))
            rows[g].append((g+"r",(focal,*pad,anchor)))
    assert sum(len(w) for group in rows.values() for _,w in group)==slots
    return rows,{g:int(g[1:])%5 for g in rows}


def oracle(records):
    def contacts(words, i):
        w=words[i];e=Counter();r=adj=0
        for j,v in enumerate(words):
            if j==i:continue
            r+=v==w
            a,b=sorted((w,v),key=len)
            if len(a)+1==len(b) and a in [b[:k]+b[k+1:] for k in range(len(b))]:
                e[a,b]+=1
                adj+=abs(i-j)==1
        n=sum(e.values())
        return (r,n,int(n>=2),adj),e
    result=Counter()
    for (ni,(p,a)),(nj,(q,b)) in combinations(enumerate(records),2):
        if p!=q:continue
        for i,u in enumerate(a):
            for j,v in enumerate(b):
                if u==v or (len(u),u[0],u[-1],study.role(i,len(a)))!=(len(v),v[0],v[-1],study.role(j,len(b))):
                    continue
                s,t=list(a),list(b)
                s[i],t[j]=t[j],s[i]
                obs=[contacts(a,i),contacts(b,j)]
                alt=[contacts(s,i),contacts(t,j)]
                delta=tuple(x+y-z-w for x,y,z,w in zip(*(r[0] for r in obs+alt)))
                e=obs[0][1]+obs[1][1]
                for _,c in alt:e.subtract(c)
                result[delta,tuple(sorted((p,k) for p,k in e.items() if k))]+=1
    return result


def verify():
    records=[("p",("paax","pax","pax")),("p",("pbbx","pbbbx","pbx")),
             ("p",("paax","pbbx","paax")),("q",("pbbx","pbx"))]
    assert oracle(records)==study.geometry(records,False)[0]==study.geometry(records,True)[0]
    for d in (-12,-1,0,1,12):
        from math import exp
        assert abs(exp(study.logprob(d))+exp(study.logprob(-d))-1)<1e-12
    empty=study.evaluate({"g0":[("x",("a","b"))],"g1":[("y",("m","n"))]},{"g0":0,"g1":1})
    assert all(v["status"]=="SPARSE" for v in empty["contrasts"].values())
    summaries={}
    for n,(ng,nr,nw) in enumerate(((43,682,5000),(45,1575,12676))):
        for truth in ("family","diffuse","repeat","uniform"):
            rows,folds=teachers(ng,nr,nw,truth)
            res=study.evaluate(rows,folds)
            assert all(not set(f["training"]).intersection(f["held"]) for f in res["fits"].values())
            summary={k:[v["status"],round(v["delta"].get("mean",0),6),v["active"],v["groups"]]
                     for k,v in res["contrasts"].items()}
            summaries[f"{n}-{truth}"]=summary
            print(n,truth,summary,flush=True)
    return summaries


if __name__=="__main__":
    summary=verify()
    out=Path(sys.argv[1])
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open("x",encoding="utf8") as f:json.dump(summary,f,indent=2)
