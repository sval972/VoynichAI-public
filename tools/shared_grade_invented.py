"""Exercise the paired layout with three invented sources and four anonymous signs."""
from itertools import permutations
import json
from math import log
from pathlib import Path
from random import Random

import numpy as np
from tools.actual_geometry_sign_practice import law

A=4
KEYS=np.asarray(list(permutations(range(A))))
SOURCE=Path("results/preparation/phase1/actual_line_geometry")


def writer(rng,n,family):
    seq=[rng.randrange(A),rng.randrange(A)]
    while len(seq)<n:
        if family=="outside" or rng.random()>.77:
            seq.append(rng.choices(range(A),weights=(4,3,2,1))[0])
        else:
            seq.append(seq[-2] if family=="A" else seq[-1])
    return seq


def events(chunks):
    return np.concatenate([np.stack((s[:-2],s[1:-1],s[2:])) for s in chunks],axis=1)


def logs(p,key,ev):
    return np.log(p[tuple(key[ev])]).sum(axis=-1)


def reader(fit,admit,grade,refs):
    tr,ar,gr=(events(rows) for rows in (fit,admit,grade))
    options={}
    for m,table in refs.items():
        fitted=[logs(table,k,tr) for k in KEYS]
        k=KEYS[int(np.argmax(fitted))]
        options[m] = (logs(table,k,ar)/ar.shape[1],logs(table,k,gr))
    m=max(options,key=lambda k:options[k][0])
    other=next(k for k in options if k!=m)
    if options[m][0]<-1.1 or options[m][0]-options[other][0]<=.05:
        return dict(call=None,gains=None,grade_events=gr.shape[1])
    _,u,direct=law(fit,A)
    gold=options[m][1]
    return dict(call=m,grade_events=gr.shape[1],
                gains=[float(gold-x) for x in (options[other][1],logs(direct,np.arange(A),gr),
                                                 np.log(u[gr[2]]).sum())])


def case(plan,refs,family,i):
    rng=Random(f"paired-width-practice/{family}/{i}")
    encode=np.array(rng.sample(range(A),A))
    generated={}
    changed=deleted=0
    # Each corresponding address has one underlying line. Views omit different
    # positions to reach their specified widths; no trigram crosses a line edge.
    for role in ("admission","grade"):
        paired=[[],[]]
        for _,_,a,b in plan[role]:
            source=writer(rng,max(a,b)+1,family)
            for w,width in enumerate((a,b)):
                keep=sorted(rng.sample(range(len(source)),width))
                v=[source[j] for j in keep]
                deleted+=len(source)-width
                if w:
                    for j in range(len(v)):
                        if rng.random()<.02:
                            v[j]=(v[j]+1)%A
                            changed+=1
                paired[w].append(encode[v])
        generated[role]=paired
    # Shared fitting locations also use one underlying line.
    sizes={}
    for role in plan["fitting"].values():
        for loc,_,width in role:sizes[loc]=max(width,sizes.get(loc,0))
    bank={loc:writer(rng,width+1,family) for loc,width in sizes.items()}
    readings=[]
    for w,wit in enumerate(("IT","ZL")):
        chunks=[]
        for loc,_,width in plan["fitting"][wit]:
            ix=sorted(rng.sample(range(len(bank[loc])),width))
            v=[bank[loc][j] for j in ix]
            if w:
                v=[(x+1)%A if rng.random()<.02 else x for x in v]
            chunks.append(encode[v])
        args=(chunks,generated["admission"][w],generated["grade"][w])
        outcome=reader(*args,refs)
        # Independent mechanism: store and faithfully recite these previously
        # generated line records. Same tape proves observational equivalence.
        copied=tuple([v.copy() for v in lines] for lines in args)
        assert outcome==reader(*copied,refs)
        readings.append(outcome)
    return dict(readings=readings,paired_omissions=deleted,paired_changes=changed,
                joint_success=all(r["call"]==family and min(r["gains"])>0 for r in readings),
                both_refuse=all(r["call"] is None for r in readings))


def main():
    plan=json.loads((SOURCE/"shared_grade_layout.json").read_bytes())["plan"]
    refs={}
    for family in ("A","B"):
        rng=Random("paired-reference/"+family)
        refs[family]=law([np.array(writer(rng,120,family)) for _ in range(256)],A)[2]
    trials={m:[case(plan,refs,m,i) for i in range(16)] for m in ("A","B","outside")}
    with (SOURCE/"shared_grade_invented.json").open("x") as f:json.dump(trials,f,indent=1)
    print([(m,sum(x["joint_success"] for x in rr),sum(x["both_refuse"] for x in rr)) for m,rr in trials.items()])


if __name__=="__main__":main()
