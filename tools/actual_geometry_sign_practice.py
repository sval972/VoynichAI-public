"""Both actual-geometry historical mocks. Prefix fits and release never read later letters."""
from collections import Counter,defaultdict
from itertools import permutations,product
from math import fsum,log,log2,exp,perm
from pathlib import Path
import itertools
from random import Random
import sys
import numpy as np
from tools import phase1_lock_calibration as c
from tools.actual_line_roster import OUT,put

BOX=Path("tmp/actual_geometry_practice")
CAP=100000


def parts(v,widths):
    assert sum(widths)==len(v) and min(widths)>=3
    at=0
    for n in widths:
        yield np.asarray(v[at:at+n],dtype=np.int32)
        at+=n


def triples(v,widths):
    return np.concatenate([np.stack((p[:-2],p[1:-1],p[2:]),axis=1) for p in parts(v,widths)])


def law(chunks,alphabet=26):
    f=np.zeros(alphabet);b=np.zeros((alphabet,alphabet));t=np.zeros((alphabet,alphabet,alphabet))
    for v in chunks:
        np.add.at(f,v,1);np.add.at(b,(v[:-1],v[1:]),1);np.add.at(t,(v[:-2],v[1:-1],v[2:]),1)
    u=(f+1)/(f.sum()+alphabet)
    bp=(b+4*u)/(b.sum(axis=1)[:,None]+4)
    p=(t+8*bp[None,:,:])/(t.sum(axis=2)[:,:,None]+8)
    assert np.max(abs(p.sum(axis=2)-1))<1e-14 and abs(sum(u)-1)<1e-14
    return f,u,p


def reference(ts,geometry):
    f,u,p=law(part for t in ts[:12] for s,widths in zip(t,geometry,strict=True) for part in parts(c.array(s),widths))
    logs=np.rint(np.log(p)*1e6).astype(np.int64)
    values=[float(logs[tuple(triples(c.array(s[j:j+144]),geometry[1]).T)].mean()/1e6)
            for t in ts[12:] for s in t for j in range(0,len(s)-143,144)]
    assert len(values)==15
    return f,logs,sorted(values)[1],p


def fit(v,ref,ts):
    hist,logs=ref[:2]
    rank=np.lexsort((np.arange(26),-np.bincount(v,minlength=26)))
    freq=np.empty(26,dtype=np.int32)
    freq[rank]=np.lexsort((np.arange(26),-hist))
    starts=[freq.copy()];rng=Random(20261206)
    for n in (4,8):
        p=freq.copy()
        for _ in range(n):
            i,j=rng.sample(range(26),2)
            p[i],p[j]=p[j],p[i]
        starts.append(p)
    starts.append(np.array(rng.sample(range(26),26),dtype=np.int32))
    swaps=np.tile(np.arange(26,dtype=np.int32),(326,1))
    for r,(i,j) in enumerate(itertools.combinations(range(26),2),1):
        swaps[r,i],swaps[r,j]=j,i
    terms,weight=np.unique(ts,axis=0,return_counts=True)
    args=[swaps[:,k] for k in terms.T]
    choices=[]
    for p in starts:
        for _ in range(65):
            vals=logs[p[args[0]],p[args[1]],p[args[2]]]@weight
            best=int(vals.argmax())
            if not best:break
            p=p[swaps[best]]
        choices.append((int(logs[tuple(p[ts].T)].sum()),tuple(map(int,p))))
    high=max(x for x,_ in choices)
    leaders=sorted({p for x,p in choices if x==high})
    seen=sorted(set(map(int,v)))
    tie=len({tuple(p[i] for i in seen) for p in leaders})>1
    return [(list(leaders[0]),high/len(ts)/1e6,tie),(freq.tolist(),float(logs[tuple(freq[ts].T)].mean()/1e6),False)]


def lse(vals):
    a=max(vals)
    return a+log(fsum(exp(v-a) for v in vals))


def integrated(logp,ts,key,observed,limit=CAP):
    # Only handles occurring in a scored triple affect its likelihood. Integrate
    # all other arbitrary extensions analytically by their identical weight.
    size=len(key);seen=set(observed)
    missing=sorted(set(map(int,ts.flatten()))-seen)
    spare=sorted(set(range(size))-{key[s] for s in seen})
    count=perm(len(spare),len(missing))
    if count>limit:return None,count
    p=np.array(key,dtype=np.int32)
    values=[]
    for vs in permutations(spare,len(missing)):
        for s,k in zip(missing,vs):p[s]=k
        values.append(float(logp[tuple(p[ts].T)].sum()))
    assert len(values)==count
    return lse(values)-log(count),count


def fixtures():
    # Compare a product integrated under a shared key to total mass using full keys.
    _,_,p=law([np.array([1,0,0,2,1,2,0])],3);lp=np.log(p)
    keys=[k for k in permutations(range(3)) if k[0]==0]
    total=0
    for x,y in product(range(3),repeat=2):
        ts=np.array([[1,0,x],[0,2,y]])
        got,count=integrated(lp,ts,[0,2,1],[0])
        exhaustive=sum(p[k[1],k[0],k[x]]*p[k[0],k[2],k[y]] for k in keys)/len(keys)
        assert abs(exp(got)-exhaustive)<1e-14
        total+=exp(got)
    assert abs(total-1)<1e-14
    x=np.array([[0,1,2],[0,1,2]])
    shared=exp(integrated(lp,x,[0,1,2],[0])[0])
    separate=exp(integrated(lp,x[:1],[0,1,2],[0])[0])**2
    assert abs(shared-separate)>1e-8
    assert integrated(lp,x,[0,1,2],[0],limit=1)==(None,2)
    assert len(triples(np.arange(12),[3,4,5]))==6


def stages(tag,geometry):
    folder=BOX/tag
    refs={m:reference(ts,geometry) for m,ts in c.load(c.BOX/"reference.json").items()}
    memo={};locks={};prefix=c.load(c.BOX/"prefix.json")
    for h,(menu,raw) in prefix.items():
        seen=list(dict.fromkeys(raw));order=seen+[i for i in range(26) if i not in seen]
        inv=np.argsort(order);v=inv[raw];options={}
        for m in menu:
            key=m,tuple(v)
            if key not in memo:memo[key]=fit(v,refs[m],triples(v,geometry[0]))
            options[m]=[(np.array(k)[inv].tolist(),s,tie) for k,s,tie in memo[key]]
        leaders=[]
        for j in range(2):
            best=max(r[j][1] for r in options.values());modes=[m for m,r in options.items() if r[j][1]==best]
            leaders.append(modes[0] if len(modes)==1 and not options[modes[0]][j][2] else None)
        locks[h]=dict(options=options,seen=seen,winner=leaders)
    seals=dict(locks=c.save(folder/"locks.json",locks));calls={}
    for h,raw in c.load(c.BOX/"first.json").items():
        x=locks[h];ts=triples(raw,geometry[1]);calls[h]=[]
        for j,m in enumerate(x["winner"]):
            ds={n:float(refs[n][1][tuple(np.array(rr[j][0])[ts].T)].mean()/1e6) for n,rr in x["options"].items()}
            calls[h].append(m if m and ds[m]>=refs[m][2] and all(ds[m]-y>.05 for n,y in ds.items() if n!=m) else None)
    seals["calls"]=c.save(folder/"calls.json",calls)
    pred={};scores={}
    for h,raw in c.load(c.BOX/"second.json").items():
        x=locks[h];pred[h]=[[x["options"][m][j][0][i] if m and i in x["seen"] else None for i in raw] for j,m in enumerate(calls[h])]
        if tag=="control":continue
        m=calls[h][0];ts=triples(raw,geometry[2]);scores[h]=dict(events=len(ts),calls=calls[h],nats={},completions={})
        if m:
            _,u,direct=law(parts(prefix[h][1],geometry[0]))
            logs=dict(prefix_unigram=float(np.log(u)[ts[:,2]].sum()),prefix_trigram=float(np.log(direct)[tuple(ts.T)].sum()))
            for name,rs in x["options"].items():
                v,n=integrated(np.log(refs[name][3]),ts,rs[0][0],x["seen"])
                label="reference" if name==m else "other"
                logs[label]=v;scores[h]["completions"][label]=n
            scores[h]["nats"]=logs
    seals["predictions"]=c.save(folder/"predictions.json",pred)
    if tag=="control":
        assert seals==c.load(c.OUT.parent/"fragment_practice/fragment.json")["sealed"];return
    seals["sign_scores"]=c.save(folder/"sign_scores.json",scores)
    grade(tag,geometry,seals,calls,pred,scores,{n:r[2] for n,r in refs.items()})


def grade(tag,geom,seals,calls,pred,scores,floors):
    rows=[];by=defaultdict(list);rivals=("other","prefix_trigram","prefix_unigram")
    prev=c.load(c.OUT.parent/"fragment_practice/fragment.json")["rows"]
    old={(r["author"],r["trial"],r["arm"],r["method"]):r for r in prev}
    for h,(a,i,arm,lang,letters) in c.load(c.BOX/"practice_key.json").items():
        r=dict(author=a,trial=i,arm=arm,**scores[h]); gains={}
        for j,name in enumerate(("trigram","frequency")):
            out=pred[h][j];ok=sum(y==z for y,z in zip(out,letters,strict=True));skip=out.count(None)
            p=old[a,i,arm,name]
            r[name]=dict(call=calls[h][j],correct=ok,wrong=144-ok-skip,abstained=skip,
                         regular_fragments_call=p["call"],regular_fragments_correct=p["correct"])
        for n in rivals:
            if not calls[h][0]:gains[n]=0.
            else:
                ls=r["nats"]
                gains[n]=(ls["reference"]-ls[n])/log(2) if ls["reference"] is not None and ls.get(n) is not None else None
        r["gain_bits"]=gains;r["right_language"]=calls[h][0]==lang
        rows.append(r);by[a,arm].append(r)
    negative=sum(bool(r["calls"][0]) for r in rows if r["arm"] in ("wrong_only","switched","outside","shuffled"))
    checks={};letter_pass=not negative;fore_pass=True
    for a in ("Guizot","Sallust"):
        rs=sorted(by[a,"full"],key=lambda r:r["trial"])
        released=[r for r in rs if r["calls"][0]]
        advantage=sum(r["trigram"]["correct"]-r["frequency"]["correct"] for r in rs)
        ok=len(released)>=3 and all(r["right_language"] and r["trigram"]["correct"]>=116 for r in released) and advantage>=58
        leave={n:[None if any(r["gain_bits"][n] is None for r in rr) else sum(r["gain_bits"][n] for r in rr)
                 for rr in [rs]+[rs[:i]+rs[i+1:] for i in range(4)]] for n in rivals}
        supported=all(x is not None and x>0 for vals in leave.values() for x in vals)
        checks[a]=dict(released=len(released),gain_over_frequency=advantage,letters_ok=ok,
                       full_and_omit_trials_0_through_3_bits=leave,bits_ok=supported)
        letter_pass &= ok;fore_pass &= supported
    put(OUT/(tag+"_practice.json"),dict(geometry=geom,seals=seals,floors=floors,rows=rows,authors=checks,
                                        negative_releases=negative,letter_pass=letter_pass,forecast_pass=bool(letter_pass and fore_pass)))
    print(tag,letter_pass,bool(letter_pass and fore_pass),negative,checks)


if __name__=="__main__":
    fixtures()
    stages("control",[[40]*12,[36]*4,[36]*4])
    for name,geom in c.load(OUT/"practice_geometry.json").items():stages(name,geom)
