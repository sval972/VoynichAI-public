"""Frozen separate-fragment practice adapter. Reuses the original search constants."""
import itertools
from collections import Counter,defaultdict
from pathlib import Path
from random import Random
import numpy as np
from tools import phase1_lock_calibration as c

OUT=Path("results/preparation/phase1/fragment_practice")
BOX=Path("tmp/fragment_practice_seals")


def blocks(v,width):
    assert len(v)%width==0
    return [v[i:i+width] for i in range(0,len(v),width)]


def triples(v,width):
    return np.concatenate([np.stack((b[:-2],b[1:-1],b[2:]),axis=1) for b in blocks(v,width)])


def mean(v,width,logs):
    t=triples(v,width)
    return float(logs[tuple(t.T)].mean()/1e6)


def model(parts,fragment):
    hist=np.zeros(26);b=np.zeros((26,26));t=np.zeros((26,26,26))
    for tri in parts[:12]:
        for s in tri:
            width=(40 if len(s)==480 else 36) if fragment else len(s)
            for v in blocks(c.array(s),width):
                np.add.at(hist,v,1)
                np.add.at(b,(v[:-1],v[1:]),1)
                np.add.at(t,(v[:-2],v[1:-1],v[2:]),1)
    u=(hist+1)/(hist.sum()+26)
    bp=(b+4*u)/(b.sum(axis=1)[:,None]+4)
    probs=(t+8*bp[None,:,:])/(t.sum(axis=2)[:,:,None]+8)
    logs=np.rint(np.log(probs)*1e6).astype(np.int64)
    samples=[mean(c.array(s[j:j+144]),36 if fragment else 144,logs)
             for tri in parts[12:] for s in tri for j in range(0,len(s)-143,144)]
    assert len(samples)==15
    return hist,logs,sorted(samples)[1]


def fit(v,ref,width):
    hist,logs,_=ref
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
    ts=triples(v,width)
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
    return [(list(leaders[0]),high/len(ts)/1e6,tie),(freq.tolist(),mean(freq[v],width,logs),False)]


def fixture():
    logs=np.arange(27).reshape(3,3,3)**2
    for s in itertools.product(range(3),repeat=6):
        for k in itertools.permutations(range(3)):
            vals=[k[i] for i in s]
            for w in (3,6):
                expected=[logs[tuple(vals[i:i+3])] for i in range(4) if i//w==(i+2)//w]
                assert mean(np.array(vals),w,logs)==sum(expected)/len(expected)/1e6
    assert [len(triples(np.arange(n),w)) for n,w in ((480,40),(144,36))]==[456,136]


def evaluate(fragment):
    geometry="fragment" if fragment else "continuous"
    folder=BOX/geometry
    models={m:model(parts,fragment) for m,parts in c.load(c.BOX/"reference.json").items()}
    locks={};memo={};width=40 if fragment else 480
    for h,(menu,raw) in c.load(c.BOX/"prefix.json").items():
        seen=list(dict.fromkeys(raw));order=seen+[i for i in range(26) if i not in seen]
        inv=np.argsort(order);v=inv[raw];options={}
        for m in menu:
            idx=m,tuple(v)
            if idx not in memo:memo[idx]=fit(v,models[m],width)
            options[m]=[(np.array(k)[inv].tolist(),strength,tie) for k,strength,tie in memo[idx]]
        winners=[]
        for j in range(2):
            best=max(r[j][1] for r in options.values())
            top=[m for m,r in options.items() if r[j][1]==best]
            winners.append(top[0] if len(top)==1 and not options[top[0]][j][2] else None)
        locks[h]=dict(options=options,seen=seen,winner=winners)
    hashes={"locks":c.save(folder/"locks.json",locks)};calls={}
    for h,raw in c.load(c.BOX/"first.json").items():
        rec=locks[h];calls[h]=[]
        for j,m in enumerate(rec["winner"]):
            ds={n:mean(np.array(rs[j][0])[raw],36 if fragment else 144,models[n][1]) for n,rs in rec["options"].items()}
            calls[h].append(m if m and ds[m]>=models[m][2] and all(ds[m]-a>.05 for n,a in ds.items() if n!=m) else None)
    hashes["calls"]=c.save(folder/"calls.json",calls)
    pred={}
    for h,v in c.load(c.BOX/"second.json").items():
        r=locks[h]
        pred[h]=[[r["options"][m][j][0][s] if m and s in r["seen"] else None for s in v] for j,m in enumerate(calls[h])]
    hashes["predictions"]=c.save(folder/"predictions.json",pred)
    old=c.load(c.OUT/"practice.json")
    if not fragment:assert hashes==old["sealed"]
    rows=[];sums=defaultdict(Counter)
    for h,(a,i,mode,lang,letters) in c.load(c.BOX/"practice_key.json").items():
        for j,method in enumerate(("trigram","frequency")):
            v=pred[h][j];ok=sum(x==y for x,y in zip(v,letters,strict=True));skip=v.count(None)
            m=calls[h][j];row=dict(author=a,trial=i,arm=mode,method=method,call=m,correct=ok,wrong=144-ok-skip,abstained=skip)
            rows.append(row)
            t=sums[a+"/"+mode+"/"+method]
            t.update({k:row[k] for k in ("correct","wrong","abstained")})
            t["assigned"]+=1;t["released"]+=int(bool(m));t["accurate_releases"]+=int(m==lang and ok>=116)
    passed=True
    for a in ("Guizot","Sallust"):
        t=sums[a+"/full/trigram"];f=sums[a+"/full/frequency"]
        passed &= t["released"]>=3 and t["released"]==t["accurate_releases"] and t["correct"]-f["correct"]>=58
    passed &= all(not t["released"] for k,t in sums.items() if k.endswith("/trigram") and k.split("/")[1] in ("wrong_only","outside","switched","shuffled"))
    obj=dict(passed=passed,summary=sums,rows=rows,sealed=hashes,thresholds={m:x[2] for m,x in models.items()})
    if not fragment:assert obj==old
    c.save(OUT/(geometry+".json"),obj)
    print(geometry,passed,[(k,t["released"],t["correct"]) for k,t in sums.items() if "/full/" in k])


if __name__=="__main__":
    fixture()
    evaluate(False)
    evaluate(True)
