"""Historical-only, separate custody, prefix fit, suffix release and practice grade."""
from collections import Counter, defaultdict
from hashlib import sha256
import itertools
import json
from pathlib import Path
from random import Random
import re
import sys
import unicodedata
from lxml import html
import numpy as np

ROOT=Path("literature/raw/RECURRENCE_HISTORIES")
OUT=Path("results/preparation/phase1/further_passage")
BOX=Path("tmp/phase1_further_passage")
LEDGER=Path("results/preparation/phase1/history_key_capacity.json")
CAL={"Sallust":"L","Guizot":"F","Villani":"I"}
HELD={"Caesar":"L","Tacitus":"L","Michelet":"F","Thiers":"F","Machiavelli":"I"}
MODEL={"L":"Livy","F":"Voltaire"}


def bytesof(x):
    return json.dumps(x,separators=(",",":"),sort_keys=True).encode()


def key(x):
    return sha256(bytesof(x)).hexdigest()


def save(path,x):
    raw=bytesof(x)+b"\n"
    path.parent.mkdir(exist_ok=True,parents=True)
    if path.exists():assert path.read_bytes()==raw
    else:
        with path.open("xb") as f:f.write(raw)
    return sha256(raw).hexdigest()


def load(p):return json.loads(p.read_bytes())


def body(rec):
    raw=(ROOT/(rec["author"]+".html")).read_bytes()
    assert sha256(raw).hexdigest()==rec["sha256"]
    index=iter(range(100000))
    doc=re.sub(r"<p(?=[\s>])",lambda _:f'<p data-cap="{next(index)}"',raw.decode())
    main=html.fromstring(doc).xpath('//*[@id="mw-content-text"]')[0]
    for node in main.xpath('.//table|.//sup|.//style|.//script|.//aside|.//blockquote|.//ol|.//ul|.//nav|.//*[@class="pagenum"]|.//*[contains(@class,"ws-noexport")]'):
        node.drop_tree()
    rows=[]
    for p in main.xpath(".//p"):
        if p.xpath('./ancestor::*[contains(@class,"reference") or contains(@class,"noprint")]'):continue
        if any(n.get("lang","").split("-")[0] not in ("",rec["language"]) for n in p.iter()):continue
        s=p.text_content()
        if s.count(" ")<20 or re.search('[«»“”„"]',s):continue
        s=re.sub("[^a-z]","",unicodedata.normalize("NFKD",s.lower().replace("œ","oe").replace("æ","ae")))
        if len(s)>=96:rows.append((int(p.get("data-cap")),s,bool(p.xpath(".//q"))))
    return {idx:s for idx,s,quote in rows[2:-2] if not quote}


def custody():
    recs={r["author"]:r for r in load(ROOT/"receipt.json")}
    caps=load(LEDGER);parts={};addresses={}
    for a in [*MODEL.values(),*CAL,*HELD]:
        paras=body(recs[a])
        if a=="Livy":
            options=[];chunk=[]
            for idx,s in paras.items():
                left=0
                while left+(n:=(480,144,144)[len(chunk)])<=len(s):
                    chunk.append([idx,left,left+n]);left+=n
                    if len(chunk)==3:options.append(chunk);chunk=[]
        else:options=caps[a]["triples"]
        sel=sorted(options,key=lambda z:key([a,z]))[:15 if a in MODEL.values() else 4]
        assert len(sel)==(15 if a in MODEL.values() else 4)
        addresses[a]=sel
        parts[a]=[[paras[p][l:r] for p,l,r in t] for t in sel]
        assert all(list(map(len,t))==[480,144,144] for t in parts[a])
    owners=defaultdict(set)
    for a,ts in parts.items():
        for tri in ts:
            for s in tri:
                for j in range(len(s)-19):owners[s[j:j+20]].add(a)
    conflicts={a:[i for i,t in enumerate(ts) if any(len(owners[s[j:j+20]])>1 for s in t for j in range(len(s)-19))] for a,ts in parts.items()}
    save(OUT/"allocation.json",dict(addresses=addresses,overlap=conflicts,ledger=sha256(LEDGER.read_bytes()).hexdigest()))
    if any(conflicts.values()):raise RuntimeError("selected cross-author overlap; no replacement")
    ref={m:parts[a] for m,a in MODEL.items()}
    save(BOX/"reference.json",ref)
    prefix={};first={};second={};grade={}
    for a,lang in CAL.items():
        for i,t in enumerate(parts[a]):
            modes=["outside"] if lang=="I" else ["full","correct_only","wrong_only","switched"]+(["shuffled"] if i<2 else [])
            for mode in modes:
                h=key(["query",a,i,mode])[:24]
                rng=Random(key(["enc",a,i,mode]))
                alphabet=list(range(26));rng.shuffle(alphabet)
                perm=list(range(26))
                if mode=="switched":
                    while any(j==v for j,v in enumerate(perm)):rng.shuffle(perm)
                encoded=[];plain=[]
                for j,s in enumerate(t):
                    v=[ord(c)-97 for c in s]
                    if mode=="shuffled":rng.shuffle(v)
                    plain.append(v)
                    encoded.append([perm[alphabet[c]] if j else alphabet[c] for c in v])
                menu=["L","F"]
                if mode=="correct_only":menu=[lang]
                elif mode=="wrong_only":menu=[m for m in menu if m!=lang]
                rng.shuffle(menu)
                prefix[h]=[menu,encoded[0]];first[h]=encoded[1];second[h]=encoded[2]
                grade[h]=[a,i,mode,lang,plain[2]]
    for n,data in (("prefix",prefix),("first",first),("second",second),("practice_key",grade)):save(BOX/(n+".json"),data)
    print("Allocated",len(addresses),"authors;",len(prefix),"opaque practice requests; cross-work leaks",sum(map(len,conflicts.values())))


def array(s):return np.array([ord(c)-97 for c in s],dtype=np.int32)


def model(parts):
    f=np.zeros(26); b=np.zeros((26,26));t=np.zeros((26,26,26))
    for tri in parts[:12]:
        for s in tri:
            v=array(s)
            np.add.at(f,v,1);np.add.at(b,(v[:-1],v[1:]),1);np.add.at(t,(v[:-2],v[1:-1],v[2:]),1)
    u=(f+1)/(f.sum()+26)
    bp=(b+4*u)/(b.sum(axis=1)[:,None]+4)
    probs=(t+8*bp[None,:,:])/(t.sum(axis=2)[:,:,None]+8)
    logs=np.rint(np.log(probs)*1000000).astype(np.int64)
    floor=sorted(score(array(s[j:j+144]),logs) for tri in parts[12:] for s in tri for j in range(0,len(s)-143,144))[1]
    return f,logs,floor


def score(v,logs):return float(logs[v[:-2],v[1:-1],v[2:]].mean()/1e6)


def fit(v,model):
    hist,logs,_=model
    counts=np.bincount(v,minlength=26)
    rank=np.lexsort((np.arange(26),-counts));freq=np.empty(26,dtype=np.int32)
    freq[rank]=np.lexsort((np.arange(26),-hist))
    starts=[freq.copy()];rng=Random(20261206)
    for n in (4,8):
        perm=freq.copy()
        for _ in range(n):
            i,j=rng.sample(range(26),2);perm[i],perm[j]=perm[j],perm[i]
        starts.append(perm)
    starts.append(np.array(rng.sample(range(26),26),dtype=np.int32))
    swaps=np.tile(np.arange(26,dtype=np.int32),(326,1))
    for r,(i,j) in enumerate(itertools.combinations(range(26),2),1):swaps[r,i],swaps[r,j]=j,i
    # Duplicate triples contribute multiplicity. Evaluate all transpositions in fixed order.
    terms,weight=np.unique(np.stack((v[:-2],v[1:-1],v[2:]),axis=1),axis=0,return_counts=True)
    args=[swaps[:,k] for k in terms.T]
    choices=[]
    for perm in starts:
        for _ in range(65):
            vals=logs[perm[args[0]],perm[args[1]],perm[args[2]]]@weight
            best=int(vals.argmax())
            if not best:break
            perm=perm[swaps[best]]
        choices.append((int(logs[perm[v[:-2]],perm[v[1:-1]],perm[v[2:]]].sum()),tuple(map(int,perm))))
    high=max(v for v,_ in choices)
    leaders=sorted({p for s,p in choices if s==high})
    observed=sorted(set(map(int,v)))
    ambiguous=len({tuple(p[j] for j in observed) for p in leaders})>1
    return [(list(leaders[0]),high/(len(v)-2)/1e6,ambiguous),(freq.tolist(),score(freq[v],logs),False)]


def fit_stage():
    models={m:model(t) for m,t in load(BOX/"reference.json").items()}
    memo={};locks={}
    for h,(menu,raw) in load(BOX/"prefix.json").items():
        observed=list(dict.fromkeys(raw));order=observed+[s for s in range(26) if s not in observed]
        inv=np.argsort(order);v=inv[raw]
        options={}
        for m in menu:
            cache=m,tuple(v)
            if cache not in memo:memo[cache]=fit(v,models[m])
            options[m]=[(np.array(k)[inv].tolist(),strength,tie) for k,strength,tie in memo[cache]]
        locks[h]=dict(options=options,seen=observed,winner=[])
        for j in range(2):
            best=max(r[j][1] for r in options.values());w=[m for m,r in options.items() if r[j][1]==best]
            locks[h]["winner"].append(w[0] if len(w)==1 and not options[w[0]][j][2] else None)
    print("Prefix seal",save(BOX/"locks.json",locks),len(memo),"distinct profile fits")


def release_stage():
    models={m:model(t) for m,t in load(BOX/"reference.json").items()}
    locks=load(BOX/"locks.json");release={}
    for h,raw in load(BOX/"first.json").items():
        x=locks[h];calls=[]
        for j,m in enumerate(x["winner"]):
            ds={name:score(np.array(rs[j][0])[raw],models[name][1]) for name,rs in x["options"].items()}
            calls.append(m if m and ds[m]>=models[m][2] and all(ds[m]-a>.05 for n,a in ds.items() if n!=m) else None)
        release[h]=calls
    print("Release seal",save(BOX/"calls.json",release))


def forecast():
    locks=load(BOX/"locks.json");calls=load(BOX/"calls.json");pred={}
    for h,v in load(BOX/"second.json").items():
        pred[h]=[[locks[h]["options"][m][j][0][s] if m and s in locks[h]["seen"] else None for s in v] for j,m in enumerate(calls[h])]
    print("Ordered-letter forecast seal",save(BOX/"predictions.json",pred))


def grade():
    calls=load(BOX/"calls.json");pred=load(BOX/"predictions.json");grades=load(BOX/"practice_key.json")
    summary=defaultdict(Counter);rows=[]
    for h,(a,i,mode,lang,letters) in grades.items():
        for j,name in enumerate(("trigram","frequency")):
            out=pred[h][j];released=calls[h][j]
            good=sum(x==y for x,y in zip(out,letters,strict=True));missing=out.count(None)
            r=dict(author=a,trial=i,arm=mode,method=name,call=released,correct=good,wrong=144-good-missing,abstained=missing)
            rows.append(r)
            tab=summary[a+"/"+mode+"/"+name]
            tab.update({k:r[k] for k in ("correct","wrong","abstained")})
            tab["released"]+=int(bool(released));tab["assigned"]+=1
            tab["accurate_releases"]+=int(bool(released) and released==lang and good>=.8*144)
    passes=True
    for a in ("Guizot","Sallust"):
        t=summary[a+"/full/trigram"];f=summary[a+"/full/frequency"]
        passes &= t["released"]>=3 and t["accurate_releases"]==t["released"] and t["correct"]-f["correct"]>=.10*576
    passes &= not any(v["released"] for k,v in summary.items() if k.endswith("/trigram") and k.split("/")[1] in ("shuffled","switched","wrong_only","outside"))
    save(OUT/"practice.json",dict(passed=passes,summary=summary,rows=rows,
        sealed={s:sha256((BOX/(s+".json")).read_bytes()).hexdigest() for s in ("locks","calls","predictions")},
        thresholds={m:model(t)[2] for m,t in load(BOX/"reference.json").items()}))
    print("Practice decision",passes)
    for k,v in summary.items():
        if k.endswith("/trigram"):print(k,dict(v))


if __name__=="__main__":
    {"custody":custody,"fit":fit_stage,"release":release_stage,"forecast":forecast,"grade":grade}[sys.argv[1]]()
