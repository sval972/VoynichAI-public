"""Grade-only swaps on a fixed exposed roster; reads sealed fits, never trains on practice."""
from hashlib import sha256
from itertools import combinations,permutations,product
from math import exp,fsum,log
from pathlib import Path
import json,sys
import numpy as np
from tools import paired_key_mixture as m
from tools.monitored_study_pass import run

base=m.base
OUT=Path("results/preparation/phase1/paired_grade_switch")
NAMES=("Guizot","Sallust")


def digest(obj):
    return sha256(json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()


def admission(banks,lines,refs,menu):
    best=max(banks[j]["best"] for j in menu)
    leaders=[j for j in menu if banks[j]["best"]==best]
    scores={};counts={}
    n=sum(len(s)-2 for s in lines)
    for lang,ref in refs.items():
        likelihood,counts[lang]=m.likelihood(lines,banks[lang],ref["model"],False)
        m.need(likelihood is not None)
        scores[lang]=likelihood/n
    j=leaders[0]
    ok=len(leaders)==1 and scores[j]>=refs[j]["floor"] and all(scores[j]-scores[k]>.05 for k in menu if k!=j)
    return dict(call=j if ok else None,reason="admit" if ok else "prefix_tie" if len(leaders)>1 else "floor_or_margin",
                leaders=leaders,scores=scores,counts=counts,events=n)


def laws(lines,banks,call,refs,prefix_laws,prefix):
    vals={};counts={}
    for j in refs:
        vals[j],counts[j]=m.likelihood(lines,banks[j],refs[j]["model"],True)
    if None in vals.values():return dict(reason="completion_cap",counts=counts,pass20=False)
    _,uni,tri=prefix_laws
    t=base.events(lines);other=next(j for j in refs if j!=call)
    rivals=[float(sum(base.copy_scores(prefix,lines))),float(np.log(tri[tuple(t)]).sum()),
            float(np.log(uni[t[2]]).sum()),vals[other]]
    margins=[vals[call]-s for s in rivals]
    return dict(call=call,reason="graded",events=t.shape[1],counts=counts,model=vals[call],
                rivals=rivals,ratios=margins,pass20=min(margins)>=base.MIN_LOG)


def invented():
    m.fixtures()
    # Exact comparison on three handles and all 27 possible continuations at fixed starts.
    # A different key is itself a normalized law; its expected probability need not be pointwise lower.
    n=3
    tri=np.ones((n,n,n));four=np.ones((n,)*4)
    for x,y in product(range(n),repeat=2):
        tri[x,y,(x+y)%n]=9+x
        for z in range(n):four[x,y,z,(x+y+2*z)%n]=14+z
    model=tuple(np.log(a/a.sum(axis=-1,keepdims=True)) for a in (tri,four))
    banks=[dict(keys=[[k] for k in ks],scores=[0,-500000]) for ks in [(0,2),(1,2)]]
    probs=[];maxerr=0.
    for bank in banks:
        masses=[]
        for x,y,z in product(range(n),repeat=3):
            lines=[np.array([0,1,x,y]),np.array([2,0,z])]
            v,_=m.likelihood(lines,bank,model,True)
            direct=0.
            for partial,w in zip(bank["keys"],bank["scores"]):
                for rest in permutations(set(range(n))-set(partial)):
                    key=partial+list(rest)
                    u,vv=[[key[j] for j in s] for s in lines]
                    direct+=exp(w/1e6+model[0][tuple(u[:3])]+model[1][tuple(u)]+model[0][tuple(vv)])/2
            direct/=1+exp(-.5)
            maxerr=max(maxerr,abs(exp(v)-direct))
            masses.append(exp(v))
        m.need(abs(fsum(masses)-1)<1e-12)
        probs.append(masses)
    m.need(maxerr<1e-12 and np.max(np.abs(np.subtract(*probs)))>.001)
    # Exercise frozen fitting and admission using invented strings only.
    def seq(pattern,n,shift=0):
        s=pattern*((n+shift)//len(pattern)+2)
        return s[shift:shift+n]
    ref={}
    for j,pattern in [("A","aaabacaaaabaabadaaaaae"),("B","hijklmnopqr")]:
        ref[j]=[[seq(pattern,n,i) if i<12 else seq(pattern+"zyx",n,i) for n in (480,144,144)] for i in range(15)]
    refs=base.references(ref,[24]*6)
    fit=base.c.array(seq("aaabacaaaabaabadaaaaae",480))
    adm=base.c.array(seq("aaabacaaaabaabadaaaaae",144,5))
    grade=base.c.array(seq("aaabacaaaabaabadaaaaae",144,11))
    switch=(np.arange(26)+1)%26
    def solve(f,a,g,registry):
        order=list(base.registry(f,registry))
        lines=base.fragment(m.mirror(f,order),[40]*12)
        bs={j:m.fitted(lines,r) for j,r in refs.items()}
        ad=admission(bs,base.fragment(m.mirror(a,order),[24]*6),refs,["A","B"])
        m.need(ad["call"]=="A")
        def score(y):
            return laws(base.fragment(m.mirror(y,order),[72,72]),bs,ad["call"],refs,base.law(lines),lines)
        return digest(bs),ad,score(g[0]),score(g[1])
    inputs=[grade,switch[grade]]
    out=solve(fit,adm,inputs,list(range(26)))
    rename=np.arange(26)[::-1]
    twin=solve(rename[fit],rename[adm],[rename[g] for g in inputs],list(rename))
    m.need(digest(out)==digest(twin) and out[2]["model"]!=out[3]["model"])
    return dict(tiny_outcomes=27,both_masses=list(map(fsum,probs)),max_error=maxerr,
                identical_global_rename=True,call=out[1]["call"],same_prefix_and_admission=True,
                authentic_model_log=out[2]["model"],deranged_model_log=out[3]["model"],
                authentic_margins=out[2]["ratios"],deranged_margins=out[3]["ratios"])


def practice(stage):
    layout=m.pinned(base.BASE/"shared_grade_layout.json",base.LAYOUT_SHA)["plan"]
    fits,admitted,forecasts,decision=[m.read_stage(s) for s in m.STAGES]
    refs=base.references(m.source("reference"),[r[2] for r in layout["admission"]])
    first=m.source("first") if stage=="prepare" else None
    second=m.source("second")
    frozen=None if stage=="prepare" else json.loads((OUT/'prepare.json').read_bytes())
    if frozen:
        m.need(sha256((OUT/'prepare.json').read_bytes()).hexdigest()==(OUT/'prepare.sha256').read_text())
    cases=[]
    for a in NAMES:
        for i in range(4):
            label=f"{a}{i}"
            if stage not in ("prepare",label):continue
            h=base.c.key(["query",a,i,"full"])[:24]
            raw=np.array(second[h])
            m.need(len(raw)==144)
            args={}
            for k,w in enumerate(base.VIEWS):
                lock=fits["locks"][h][w]
                banks=fits["banks"][lock["bank"]]
                prefix=base.fragment(lock["prefix"],lock["widths"])
                call=admitted[h][w]["call"]
                m.need(call is not None)
                if stage=="prepare":
                    y=base.fragment(m.mirror(first[h],lock["order"]),[r[k+2] for r in layout["admission"]])
                    m.need(admission(banks,y,refs,lock["menu"])==admitted[h][w])
                args[w]=(lock["order"],banks,call,base.law(prefix),prefix)
            def parts(raw):
                z=base.fragment(raw,[r[3] for r in layout["grade"]])
                it=[s.copy() for s in z]
                it[2]=np.append(it[2],it[2][-1])
                it[4]=it[4][:-1]
                return dict(IT=it,ZL=z)
            def score(view_lines):
                scores={}
                for w,row in view_lines.items():
                    order,bank,call,pr,prefix=args[w]
                    scores[w]=laws([m.mirror(s,order) for s in row],bank,call,refs,pr,prefix)
                return scores
            original=parts(raw)
            if stage=="prepare":
                m.need(score(original)==forecasts[h])
            pairs=[]
            excluded=0
            for x,y in combinations(range(26),2):
                lookup=np.arange(26);lookup[x],lookup[y]=y,x
                moved=parts(lookup[raw])
                changes={w:sum(int(np.count_nonzero(s[2:]!=t[2:])) for s,t in zip(original[w],moved[w],strict=True)) for w in original}
                if min(changes.values())<29:
                    excluded+=1
                    continue
                pairs.append(dict(swap=[x,y],changed=changes))
            if stage=="prepare":
                cases.append(dict(label=label,handle=h,eligible=pairs,excluded=excluded))
            else:
                case=next(c for c in frozen["cases"] if c["label"]==label)
                m.need(case==dict(label=label,handle=h,eligible=pairs,excluded=excluded))
                for pair in pairs:
                    x,y=pair["swap"];lookup=np.arange(26);lookup[x],lookup[y]=y,x
                    pair["views"]=score(parts(lookup[raw]))
                    pair["joint"]=base.joint(pair["views"]) if all(r["reason"]=="graded" for r in pair["views"].values()) else None
                return dict(label=label,eligible=len(pairs),excluded=excluded,rows=pairs)
    m.need(stage=="prepare" and len(cases)==8)
    return dict(replayed_views=16,cases=cases)


if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="invented":
        OUT.mkdir(parents=True,exist_ok=False)
        run(OUT,mode,invented,cpu_cap=45,memory_cap=512*1024**2)
    else:
        m.need(mode=="prepare" or mode in {f"{a}{i}" for a in NAMES for i in range(4)})
        m.need(json.loads((OUT/'invented.json').read_bytes())["identical_global_rename"])
        run(OUT,mode,lambda:practice(mode),cpu_cap=90,memory_cap=512*1024**2)
        raw=(OUT/(mode+'.json')).read_bytes()
        m.need(len(raw)<=3*1024**2)
        if mode=="prepare":
            with (OUT/'prepare.sha256').open('x') as f:f.write(sha256(raw).hexdigest())

