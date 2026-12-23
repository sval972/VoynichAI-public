"""Conditional sign-law rehearsal. Each view fits and admits without the grade."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from math import exp, log
from pathlib import Path
from time import process_time

import numpy as np

from tools import phase1_lock_calibration as c
from tools.actual_geometry_sign_practice import fit, law, triples
from tools.practice_fourgram_order import models, PINS
from tools.shared_grade_prefix_copy import reference_log

BASE=Path("results/preparation/phase1/actual_line_geometry")
LAYOUT_SHA="12b025f87e5e83928b8c98faa5d511ebd8d45a02b088dccfa8ea523d49c5c7a9"
VIEWS=("IT","ZL")
NAMES=("copy","prefix_trigram","prefix_unigram","other_reference")
ALPHA=26
MIN_LOG=log(20)


def fragment(raw,widths):
    assert len(raw)==sum(widths)
    return list(np.split(np.asarray(raw,dtype=int),np.cumsum(widths)[:-1]))


def events(lines):
    return np.concatenate([np.stack((s[:-2],s[1:-1],s[2:])) for s in lines],axis=1)


def copy_scores(donors,lines,alphabet=26):
    donor=np.concatenate(donors);n=len(donor)
    ends=np.cumsum(list(map(len,donors)))-1
    eligible=np.ones(n,dtype=bool);eligible[ends]=False
    origins=np.arange(n)[eligible]
    emit=np.where(np.arange(alphabet)[:,None]==donor,.98,.02/(alphabet-1))
    scores=[]
    for line in lines:
        prob=np.full(n,1/n);v=0.
        for i,y in enumerate(line):
            if i:
                following=np.full(n,(.125+.875*prob[ends].sum())/n)
                following[origins+1]+=.875*prob[origins]
                prob=following
            weighted=prob*emit[y];mass=weighted.sum();prob=weighted/mass
            if i>=2:v+=log(mass)
        scores.append(v)
    return scores


def registry(prefix,universe):
    assert len(universe)==ALPHA and len(set(universe))==ALPHA
    seen=list(dict.fromkeys(prefix))
    if not set(seen)<=set(universe):
        return None
    return {a:i for i,a in enumerate(seen+[v for v in universe if v not in seen])}


def fit_admit(prefix,admission,universe,refs,menu,cache):
    raw=np.concatenate(prefix)
    trans=registry(raw,universe)
    if trans is None or any(int(v) not in trans for s in admission for v in s):
        return dict(call=None,reason="alphabet")
    convert=lambda rows:[np.array([trans[int(v)] for v in s],dtype=int) for s in rows]
    x=convert(prefix);y=convert(admission)
    ts=events(x);ar=events(y);v=np.concatenate(x)
    ck=(tuple(v),tuple(map(len,x)))
    if ck not in cache:
        cache[ck]={m:fit(v,(ref["frequency"],ref["integer"]),ts.T)[0] for m,ref in refs.items()}
    fits=cache[ck]
    high=max(fits[m][1] for m in menu)
    leaders=[m for m in menu if fits[m][1]==high]
    m=leaders[0]
    scores={j:float(refs[j]["integer"][tuple(np.array(f[0])[ar])].mean()/1e6) for j,f in fits.items()}
    good=len(leaders)==1 and not fits[m][2] and scores[m]>=refs[m]["floor"] and all(scores[m]-scores[j]>.05 for j in menu if j!=m)
    return dict(call=m if good else None,reason="admit" if good else "fit_or_floor",transport=trans,
                keys={j:f[0] for j,f in fits.items()},seen=sorted(set(v)),prefix=x)


def evaluate(lock,lines,refs,sheets):
    m=lock["call"]
    if not m:return dict(call=None,reason=lock["reason"],pass20=False)
    trans=lock["transport"]
    if any(int(v) not in trans for s in lines for v in s):
        return dict(call=m,reason="outside_predeclared_alphabet",pass20=False)
    y=[np.array([trans[int(v)] for v in s]) for s in lines]
    d=lock["prefix"];_,u,p=law(d)
    cs=copy_scores(d,y)
    other=next(j for j in refs if j!=m)
    base=[];prev=np.zeros(5)
    for stop in range(1,len(y)+1):
        if stop<len(y) and sheets[stop]==sheets[stop-1]:continue
        lines_so_far=y[:stop];t=events(lines_so_far)
        try:
            a,n=reference_log(lines_so_far,lock["keys"][m],lock["seen"],refs[m]["model"])
            b,_=reference_log(lines_so_far,lock["keys"][other],lock["seen"],refs[other]["model"])
        except RuntimeError as exc:
            if str(exc)!="shared key completion cap":raise
            return dict(call=m,reason="completion_cap",pass20=False)
        now=np.array([a,sum(cs[:stop]),np.log(p[tuple(t)]).sum(),np.log(u[t[2]]).sum(),b])
        base.append(dict(sheet=sheets[stop-1],increment=(now-prev).tolist()))
        prev=now
    ratios=prev[0]-prev[1:]
    return dict(call=m,reason="graded",pass20=bool(np.min(ratios)>=MIN_LOG),log_laws=prev.tolist(),
                log_ratios=ratios.tolist(),sheets=base,events=sum(len(s)-2 for s in y),completions=n)


def references(source,adm_widths):
    out={}
    for m,ts in source.items():
        training=[c.array(s) for triple in ts[:12] for s in triple]
        frequency=law(training)[0];M=models(training);integer=np.rint(M[0]*1e6).astype(np.int64)
        windows=[events(fragment(c.array(s[j:j+144]),adm_widths)) for triple in ts[12:]
                 for s in triple for j in range(0,len(s)-143,144)]
        assert len(windows)==15
        out[m]=dict(model=M,integer=integer,frequency=frequency,
                    floor=sorted(float(integer[tuple(t)].mean()/1e6) for t in windows)[1])
    return out


def draw_line(rng,n,table,start):
    v=list(rng.choice(ALPHA,2,p=start))
    for i in range(2,n):v.append(rng.choice(ALPHA,p=table[v[-2],v[-1]]))
    return np.asarray(v)


def sample_copy(rng,n,lines):
    raw=np.concatenate(lines);ends=set(np.cumsum(list(map(len,lines)))-1)
    out=[];at=0
    for j in range(n):
        if j==0 or at in ends or rng.random()<.125:at=rng.integers(len(raw))
        else:at+=1
        x=raw[at]
        if rng.random()<.02:
            b=rng.integers(ALPHA-1);x=b+(b>=x)
        out.append(x)
    return np.array(out)


def observe(rng,latent,n,distorted):
    if not distorted:return latent[:n]
    keep=rng.random(len(latent))>=.05
    x=latent[keep][:n].copy()
    if len(x)!=n:raise RuntimeError("invented latent reserve exhausted")
    flags=rng.random(n)<.02
    b=rng.integers(ALPHA-1,size=n)
    x[flags]=(b+(b>=x))[flags]
    return x


def synthetic(i,layout,refs,started):
    rng=np.random.default_rng(1212202611+i)
    family=("F","L")[i%2]
    original=refs[family]
    ref=np.exp(original["model"][0]);start=(original["frequency"]+1)/(original["frequency"].sum()+ALPHA)
    # Every shared address gets one latent line. The observed lengths and
    # scoring order in each role are those in the published certificate.
    def bank(rows):
        return {loc:draw_line(rng,n+80,ref,start) for loc,n in rows.items()}
    maxfit={}
    for w in VIEWS:
        for loc,_,n in layout["fitting"][w]:maxfit[loc]=max(maxfit.get(loc,0),n)
    fbank=bank(maxfit)
    abank=bank({loc:max(a,b) for loc,_,a,b in layout["admission"]})
    cleanZ=[fbank[loc][:n] for loc,_,n in layout["fitting"]["ZL"]]
    _,u,p=law(cleanZ)
    gbank= {loc:draw_line(rng,max(a,b)+80,p,u) for loc,_,a,b in layout["grade"]}
    cbank= {loc:sample_copy(rng,max(a,b),cleanZ) for loc,_,a,b in layout["grade"]}
    # Same fitted history for clean and copy arms. Distorted and clean also
    # share the latent history, with new observation errors on all three roles.
    outputs={}
    for distorted in (False,True):
        cache={}
        for k,w in enumerate(VIEWS):
            prefix=[observe(rng,fbank[loc],n,distorted) for loc,_,n in layout["fitting"][w]]
            admission=[observe(rng,abank[row[0]],row[k+2],distorted) for row in layout["admission"]]
            key=np.random.default_rng(53111+3*i+k).permutation(ALPHA)
            lock=fit_admit([key[x] for x in prefix],[key[x] for x in admission],list(range(ALPHA)),refs,("F","L"),cache)
            for label,bk in ([("distorted",gbank)] if distorted else [("clean",gbank),("copy",cbank)]):
                grade=[key[observe(rng,bk[r[0]],r[k+2],distorted)] for r in layout["grade"]]
                outputs.setdefault(label,{})[w]=evaluate(lock,grade,refs,[r[1] for r in layout["grade"]])
            if process_time()-started>1600:raise RuntimeError("CPU cap")
    return outputs


def joint(row):
    return row["IT"]["pass20"] and row["ZL"]["pass20"] and row["IT"]["call"]==row["ZL"]["call"]


def historical(data,layout,refs):
    rows=[];cache={}
    for a,lang in (("Guizot","F"),("Sallust","L"),("Villani","I")):
        for i in range(4):
            arms=["outside"] if lang=="I" else ["full","wrong_only","switched"]+(["shuffled"] if i<2 else [])
            for arm in arms:
                h=c.key(["query",a,i,arm])[:24];menu,pre=data["prefix"][h]
                y=fragment(data["second"][h],[r[3] for r in layout["grade"]])
                gr={"ZL":y,"IT":[s.copy() for s in y]}
                gr["IT"][2]=np.append(y[2],y[2][-1]);gr["IT"][-1]=y[-1][:-1]
                rr={}
                for k,w in enumerate(VIEWS):
                    f=fragment(pre,[r[2] for r in layout["fitting"][w]])
                    adm=fragment(data["first"][h],[r[k+2] for r in layout["admission"]])
                    assert list(map(len,gr[w]))==[r[k+2] for r in layout["grade"]]
                    lock=fit_admit(f,adm,range(ALPHA),refs,menu,cache)
                    rr[w]=evaluate(lock,gr[w],refs,[r[1] for r in layout["grade"]])
                    if i==0 and arm in ("full","outside"):
                        rename=np.random.default_rng(1947).permutation(ALPHA)
                        twin=fit_admit([rename[s] for s in f],[rename[s] for s in adm],rename,refs,menu,cache)
                        assert rr[w]==evaluate(twin,[rename[s] for s in gr[w]],refs,[r[1] for r in layout["grade"]])
                rows.append(dict(author=a,trial=i,arm=arm,views=rr,joint=joint(rr),
                                 correct_joint=bool(joint(rr) and rr["IT"]["call"]==lang)))
    return rows


def main():
    from tools.paired_law_tiny import fixtures
    fixtures()
    started=process_time()
    raw=(BASE/"shared_grade_layout.json").read_bytes()
    assert sha256(raw).hexdigest()==LAYOUT_SHA
    layout=json.loads(raw)["plan"]
    pins={**PINS,"first":"ff9436547596751695f06d4e8c0515367b18d31265af99bebf35a4d6bb3c65bd"}
    data={}
    for n,p in pins.items():
        raw=(c.BOX/(n+".json")).read_bytes()
        assert sha256(raw).hexdigest()==p,n
        data[n]=json.loads(raw)
    refs=references(data["reference"],[r[2] for r in layout["admission"]])
    assert all(r[2]==r[3] for r in layout["admission"])
    output=BASE/"paired_law_practice"
    output.mkdir(exist_ok=False)
    hist=historical(data,layout,refs)
    (output/"historical.json").write_text(json.dumps(hist))
    tallies=Counter()
    with (output/"invented.jsonl").open("x") as f:
        for i in range(100):
            sets=synthetic(i,layout,refs,started)
            for m,rr in sets.items():tallies[m]+=int(joint(rr))
            f.write(json.dumps(dict(trial=i,views=sets))+"\n")
            f.flush()
            if f.tell()>16*1024**2:raise RuntimeError("byte cap")
    outcome={a:sum(r["correct_joint"] for r in hist if r["arm"]=="full" and r["author"]==a) for a in ("Guizot","Sallust")}
    false=sum(r["joint"] for r in hist if r["arm"]!="full")
    result=dict(historical=outcome,negative_calls=false,invented=dict(tallies),cpu=process_time()-started,
                passed=min(outcome.values())>=3 and false==0 and max(tallies.values())<=5)
    (output/"decision.json").write_text(json.dumps(result,indent=1))
    print(result)


if __name__=="__main__":
    from tools.monitored_study_pass import run
    box=BASE/"paired_law_resources"
    box.mkdir(exist_ok=False)
    run(box,"practice",main,cpu_cap=1600,memory_cap=512*1024**2)
