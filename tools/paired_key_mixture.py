"""Exposed historical practice. Gold-free prefix, admission and forecast processes."""
from hashlib import sha256
from itertools import combinations, islice, permutations, product
import json
from math import exp, fsum, log, perm
from pathlib import Path
from random import Random
import sys

import numpy as np

from tools import paired_law_practice as base
from tools.monitored_study_pass import run

OUT = Path("results/preparation/phase1/paired_key_mixture")
FIRST_SHA = "ff9436547596751695f06d4e8c0515367b18d31265af99bebf35a4d6bb3c65bd"
STAGES = ("prefix", "admission", "forecast", "decision")
CPU = (150, 240, 240, 15)
MAX_COMPLETIONS = 100000
BATCH = 256


def need(ok):
    if not ok:
        raise ValueError("practice integrity check")


def roster():
    # This fixed list of opaque offers selects the original 32 of 40 practice cases.
    return {base.c.key(["query", author, i, arm])[:24]:(author,i,arm)
            for author in ("Guizot","Sallust","Villani") for i in range(4)
            for arm in (["outside"] if author=="Villani" else
                        ["full","wrong_only","switched"]+(["shuffled"] if i<2 else []))}


def pinned(path, digest):
    raw=path.read_bytes()
    need(sha256(raw).hexdigest()==digest)
    return json.loads(raw)


def source(name):
    pin=FIRST_SHA if name=="first" else base.PINS[name]
    return pinned(base.c.BOX/(name+".json"),pin)


def read_stage(name):
    raw=(OUT/(name+".json")).read_bytes()
    need(len(raw)<=24*1024**2 and not (OUT/(name+".fault.json")).exists())
    digest=sha256(raw).hexdigest()
    need((OUT/(name+".sha256")).read_text()==digest)
    return json.loads(raw)


def lse(values):
    return float(np.logaddexp.reduce(values))


def leader_search(v,ref,events):
    # Same four starts, candidate traversal, stopping and integer objective as actual_geometry_sign_practice.fit.
    n=26
    rank=np.lexsort((np.arange(n),-np.bincount(v,minlength=n)))
    freq=np.empty(n,dtype=np.int32)
    freq[rank]=np.lexsort((np.arange(n),-ref["frequency"]))
    starts=[freq.copy()]
    rng=Random(20261206)
    for width in (4,8):
        key=freq.copy()
        for _ in range(width):
            i,j=rng.sample(range(n),2)
            key[i],key[j]=key[j],key[i]
        starts.append(key)
    starts.append(np.array(rng.sample(range(n),n),dtype=np.int32))
    swaps=np.tile(np.arange(n,dtype=np.int32),(326,1))
    for row,(i,j) in enumerate(combinations(range(n),2),1):
        swaps[row,i],swaps[row,j]=j,i
    terms,counts=np.unique(events.T,axis=0,return_counts=True)
    args=[swaps[:,col] for col in terms.T]
    table=ref["integer"]
    scores=[]
    for k in starts:
        for _ in range(65):
            strengths=table[k[args[0]],k[args[1]],k[args[2]]]@counts
            choice=int(strengths.argmax())
            if not choice:break
            k=k[swaps[choice]]
        scores.append((int(table[tuple(k[events])].sum()),tuple(map(int,k))))
    best=max(x for x,_ in scores)
    return best,sorted({key for x,key in scores if x==best})


def neighborhood(leaders,seen):
    found=set()
    for key in leaders:
        found.add(tuple(key[:seen]))
        for i,j in combinations(range(len(key)),2):
            if i>=seen:continue
            k=list(key)
            k[i],k[j]=k[j],k[i]
            found.add(tuple(k[:seen]))
    return sorted(found)


def fitted(lines,ref):
    v=np.concatenate(lines)
    seen=len(set(v))
    need(set(v)==set(range(seen)))
    t=base.events(lines)
    best,leaders=leader_search(v,ref,t)
    baseline=base.fit(v,(ref["frequency"],ref["integer"]),t.T)[0]
    need(best/t.shape[1]/1e6==baseline[1] and tuple(baseline[0])==leaders[0])
    need(baseline[2]==(len({k[:seen] for k in leaders})>1))
    keys=np.asarray(neighborhood(leaders,seen),dtype=int)
    weights=ref["integer"][tuple(keys[:,idx] for idx in t)].sum(axis=1,dtype=np.int64)
    return dict(best=best,leaders=len(leaders),keys=keys.tolist(),scores=weights.tolist())


def event_indices(lines, fourgram):
    # Grade begins each line with one trigram. Admission uses trigrams at every event.
    tri=np.array([tuple(row[i-2:i+1]) for row in lines for i in
                  (range(2,3) if fourgram else range(2,len(row)))],dtype=int).T
    four=np.array([tuple(row[i-3:i+1]) for row in lines for i in range(3,len(row))],dtype=int).reshape(-1,4).T
    return tri,four


def likelihood(lines,bank,model,fourgram):
    tri,four=event_indices(lines,fourgram)
    n=model[0].shape[0]
    s=len(bank["keys"][0])
    active=sorted(set(np.concatenate(lines))-set(range(s)))
    count=perm(n-s,len(active))
    if count>MAX_COMPLETIONS:return None,count
    # For each partial key all compatible full keys have equal multiplicity per active assignment.
    terms=[]
    trigrams,fourgrams=model
    for key in bank["keys"]:
        free=sorted(set(range(n))-set(key))
        orders=permutations(free,len(active))
        blocks=[]
        while batch:=list(islice(orders,BATCH)):
            ks=np.zeros((len(batch),n),dtype=np.intp)
            ks[:,:s]=key
            if active:ks[:,active]=batch
            values=trigrams[tuple(ks[:,idx] for idx in tri)].sum(axis=1)
            if fourgram and four.shape[1]:
                values+=fourgrams[tuple(ks[:,idx] for idx in four)].sum(axis=1)
            blocks.append(lse(values))
        terms.append(lse(blocks)-log(count))
    scores=np.asarray(bank["scores"],dtype=float)/1e6
    return lse(scores+terms)-lse(scores),count


def mirror(raw,order):
    trans={v:i for i,v in enumerate(order)}
    return np.array([trans[v] for v in raw],dtype=int)


def compute(stage):
    ids=sorted(roster())
    if stage=="decision":
        calls=read_stage("forecast")
        rows=[]
        for h in ids:
            a,i,arm=roster()[h]
            x,y=[calls[h][v] for v in base.VIEWS]
            joint=x.get("pass20",False) and y.get("pass20",False) and x["call"]==y["call"]
            rows.append(dict(author=a,trial=i,arm=arm,handle=h,joint=joint,
                    correct=bool(joint and arm=="full" and x["call"]=={"Guizot":"F","Sallust":"L"}.get(a))))
        correct={a:sum(r["correct"] for r in rows if r["author"]==a) for a in ("Guizot","Sallust")}
        false=sum(r["joint"] for r in rows if r["arm"]!="full")
        complete=all(cell["reason"]!="completion_cap" for v in calls.values() for cell in v.values())
        return dict(rows=rows,correct=correct,false=false,complete=complete,passed=bool(complete and min(correct.values())>=3 and false==0))
    layout=pinned(base.BASE/"shared_grade_layout.json",base.LAYOUT_SHA)["plan"]
    refs=base.references(source("reference"),[r[2] for r in layout["admission"]])
    if stage=="prefix":
        inputs=source("prefix")
        banks={};locks={}
        for h in ids:
            menu,raw=inputs[h]
            order=list(base.registry(raw,range(26)))
            v=mirror(raw,order)
            locks[h]={}
            for w in base.VIEWS:
                lengths=[r[2] for r in layout["fitting"][w]]
                token=base.c.key([list(map(int,v)),lengths])
                if token not in banks:
                    lines=base.fragment(v,lengths)
                    banks[token]={m:fitted(lines,ref) for m,ref in refs.items()}
                locks[h][w]=dict(order=order,menu=menu,bank=token,prefix=v.tolist(),widths=lengths)
        return dict(locks=locks,banks=banks)
    fits=read_stage("prefix")
    previous=read_stage("admission") if stage=="forecast" else None
    inputs=source("first" if stage=="admission" else "second")
    out={}
    for h in ids:
        out[h]={}
        for k,w in enumerate(base.VIEWS):
            lock=fits["locks"][h][w];bank=fits["banks"][lock["bank"]]
            if previous is not None and previous[h][w]["call"] is None:
                out[h][w]=dict(call=None,reason=previous[h][w]["reason"],events=0,pass20=False)
                continue
            raw=mirror(inputs[h],lock["order"])
            if stage=="admission":
                lines=base.fragment(raw,[r[2+k] for r in layout["admission"]])
            else:
                lines=base.fragment(raw,[r[3] for r in layout["grade"]])
                if w=="IT":
                    lines[2]=np.append(lines[2],lines[2][-1])
                    lines[4]=lines[4][:-1]
                need(list(map(len,lines))==[r[2+k] for r in layout["grade"]])
            n=sum(len(l)-2 for l in lines)
            need(n==(132 if stage=="admission" else 134))
            vals={};counts={}
            for m in refs:
                vals[m],counts[m]=likelihood(lines,bank[m],refs[m]["model"],stage=="forecast")
            if None in vals.values():
                out[h][w]=dict(reason="completion_cap",call=None,events=0,pass20=False,counts=counts)
                continue
            if stage=="admission":
                menu=lock["menu"]
                leaders=[m for m in menu if bank[m]["best"]==max(bank[j]["best"] for j in menu)]
                scores={m:v/n for m,v in vals.items()}
                m=leaders[0]
                good=len(leaders)==1 and scores[m]>=refs[m]["floor"] and all(scores[m]-scores[j]>.05 for j in menu if j!=m)
                out[h][w]=dict(call=m if good else None,reason="admit" if good else "prefix_tie" if len(leaders)>1 else "floor_or_margin",
                               scores=scores,leaders=leaders,counts=counts,events=n)
            else:
                m=previous[h][w]["call"];other=next(j for j in refs if j!=m)
                prefix=base.fragment(lock["prefix"],lock["widths"])
                _,uni,tri=base.law(prefix)
                t=base.events(lines)
                rivals=[float(sum(base.copy_scores(prefix,lines))),float(np.log(tri[tuple(t)]).sum()),
                        float(np.log(uni[t[2]]).sum()),vals[other]]
                ratios=[vals[m]-v for v in rivals]
                out[h][w]=dict(call=m,reason="graded",events=n,counts=counts,model=vals[m],rivals=rivals,
                               ratios=ratios,pass20=min(ratios)>=base.MIN_LOG)
    return out


def fixtures():
    # Enumerate normalized stream laws for two fragment starts and compare all latent completions directly.
    n=3
    a=np.arange(1,n**3+1,dtype=float).reshape((n,)*3)
    b=np.arange(1,n**4+1,dtype=float).reshape((n,)*4)
    model=(np.log(a/a.sum(axis=-1,keepdims=True)),np.log(b/b.sum(axis=-1,keepdims=True)))
    bank=dict(keys=[[0],[2]],scores=[-300000,700000])
    for four in (False,True):
        total=0
        for x,y,z in product(range(n),repeat=3):
            lines=[np.array([0,1,x,y]),np.array([2,1,z])]
            observed,count=likelihood(lines,bank,model,four)
            direct=0.
            for key,score in zip(bank["keys"],bank["scores"]):
                paths=[]
                for permuted in permutations(set(range(n))-set(key)):
                    K=key+list(permuted)
                    u,v=[[K[i] for i in r] for r in lines]
                    paths.append(exp(model[0][tuple(u[:3])]+
                                     (model[1][tuple(u)] if four else model[0][tuple(u[1:])])+model[0][tuple(v)]))
                direct+=exp(score/1e6)*fsum(paths)/len(paths)
            direct/=fsum(exp(i/1e6) for i in bank["scores"])
            need(abs(exp(observed)-direct)<1e-13 and count==2)
            total+=exp(observed)
        need(abs(total-1)<1e-12)
    need(neighborhood([(0,1,2),(0,2,1)],1)==[(0,),(1,),(2,)])
    lines=[np.array([0,1,2,0])]
    one=dict(keys=[[1]],scores=[15])
    got,_=likelihood(lines,one,model,True)
    v,_=base.reference_log(lines,[1,0,2],[0],model)
    need(abs(got-v)<1e-12)
    text=[7,20,7,2];reg=list(range(26));ren=reg[::-1]
    need(np.array_equal(mirror(text,list(base.registry(text,reg))),mirror([ren[i] for i in text],list(base.registry([ren[i] for i in text],ren)))))
    need(len(neighborhood([(0,1,2),(2,1,0)],3))==6)


def execute(stage):
    if stage=="tiny":
        fixtures()
        return
    if stage=="prefix":OUT.mkdir(parents=True,exist_ok=False)
    run(OUT,stage,lambda:compute(stage),cpu_cap=CPU[STAGES.index(stage)],memory_cap=512*1024**2)
    data=(OUT/(stage+".json")).read_bytes()
    need(len(data)<=24*1024**2)
    with (OUT/(stage+".sha256")).open("x") as f:f.write(sha256(data).hexdigest())


if __name__=="__main__":
    execute(sys.argv[1])

