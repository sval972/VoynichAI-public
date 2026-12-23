"""Licensed historical prose and independently generated artificial keys only."""
from collections import Counter
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import gzip
import hmac
import json
import math
import re
import sys

import numpy as np

from tools.monitored_study_pass import run

OUT=Path("results/preparation/phase1/z408_shape_practice")
KEY=Path("tmp/z408_shape_practice_01/seed.bin")
GEN=Path("results/E055/v1/English_GEN_tokens.jsonl.gz")
HERB=Path("results/E087/v1/EN/paragraph_spans.jsonl.gz")


def as_array(text):
    return np.frombuffer(text.encode("ascii"),np.uint8).astype(int)-97


def reference():
    counts=np.zeros(26); pairs=np.zeros((26,26)); triples=np.zeros((26,26,26))
    calibration={}
    with gzip.open(GEN,"rb") as f:
        for line in f:
            r=json.loads(line)
            assert r["role"]=="fit"
            ch=int(r["verse_id"].split(".")[1])
            words=[t["outputs"].get("EN_LETTERS","").lower() if t["eligible"] else ""
                   for t in r["tokens"] if t["kind"]=="word"]
            for valid,items in groupby(words,lambda w:bool(re.fullmatch("[a-z]+",w))):
                if not valid:
                    if ch>40:calibration.setdefault(ch,[]).append("")
                    continue
                s="".join(items)
                if ch>40:
                    runs=calibration.setdefault(ch,[""])
                    runs[-1]+=s
                else:
                    v=as_array(s)
                    np.add.at(counts,v,1)
                    np.add.at(pairs,(v[:-1],v[1:]),1)
                    np.add.at(triples,(v[:-2],v[1:-1],v[2:]),1)
    unit=(1+counts)/(26+sum(counts))
    bigram=(pairs+4*unit)/(pairs.sum(axis=1)[:,None]+4)
    logs=np.log((triples+8*bigram)/(triples.sum(axis=2)[:,:,None]+8))
    cuts=[]
    for runs in calibration.values():
        for s in runs:
            for start in range(0,len(s)-67,68):
                v=as_array(s[start:start+68])
                cuts.append(float(logs[v[:-2],v[1:-1],v[2:]].mean()))
    return unit,logs,sorted(cuts)[math.ceil(.05*len(cuts))-1],len(cuts)


def offers():
    possible=[]
    with gzip.open(HERB,"rb") as fp:
        for line in fp:
            r=json.loads(line)
            if r["usage"]!="fit":continue
            words=[]
            for t in r["spans"]:
                if t["kind"]!="word":continue
                v=t["target"]
                if not t["eligible"] or not v or not re.fullmatch("[a-z]+",v.lower()):break
                words.append(v.lower())
            s="".join(words)
            if len(s)>=390:
                rank=sha256(("opaque-390-v1/"+r["paragraph_id"]).encode()).digest()
                possible.append((rank,r["group"],r["paragraph_id"],s[:390]))
    assert len(possible)==311 and len({p[1] for p in possible})==184
    seen=set(); rows=[]
    for _,group,ident,s in sorted(possible):
        if group in seen:continue
        seen.add(group);rows.append((ident,as_array(s)))
        if len(rows)==8:return rows
    raise ValueError("insufficient source groups")


def solve(prefix,anchors,unit,logs,cut,counts):
    # The only data arguments here are the anonymized prefix, anchor values,
    # reference model and shared publicly specified virtual-handle counts.
    fit,validation=prefix[:204],prefix[204:]
    available=np.bincount(fit,minlength=54)>0
    for sign in anchors:available[sign]=True
    freq=np.bincount(fit,minlength=54)
    order=sorted(set(range(54))-anchors.keys(),key=lambda k:(-freq[k],k))
    remain=counts.copy()
    for letter in anchors.values():remain[letter]=max(0,remain[letter]-1)
    slots=sorted(((-unit[l]/counts[l],l) for l in range(26) for _ in range(remain[l])))
    start=np.zeros(54,dtype=int)
    for k,(_,l) in zip(order,slots):start[k]=l
    for k,l in anchors.items():start[k]=l
    def release(key):
        decoded=key[validation]
        known=(decoded>=0)&available[validation]
        valid=known[:-2]&known[1:-1]&known[2:]
        evidence=np.where(valid,logs[decoded[:-2],decoded[1:-1],decoded[2:]],-math.log(26))
        return bool(valid.mean()>=.5 and evidence.mean()>cut),int(valid.sum())
    def log_scores(keys):
        v=keys[:,fit]
        return logs[v[:,:-2],v[:,1:-1],v[:,2:]].sum(axis=1)
    rand=np.random.default_rng(893107)
    keys=np.tile(start,(12,1))
    mutable=np.array([k for k in order if available[k]])
    for j in range(1,12):keys[j,mutable]=rand.permutation(keys[j,mutable])
    scores=log_scores(keys); best=keys.copy(); best_score=scores.copy()
    ix=np.arange(12)
    for step in range(4000):
        new=keys.copy()
        a,b=rand.choice(mutable,size=(2,12))
        swap=rand.random(12)<.5
        new[ix[swap],a[swap]]=keys[ix[swap],b[swap]]
        new[ix[swap],b[swap]]=keys[ix[swap],a[swap]]
        new[ix[~swap],a[~swap]]=rand.integers(26,size=(~swap).sum())
        trial=log_scores(new)
        take=(trial-scores)>=(4*(.1/4)**(step/3999))*np.log(rand.random(12))
        keys[take]=new[take];scores[take]=trial[take]
        improve=scores>best_score
        best[improve]=keys[improve]; best_score[improve]=scores[improve]
    winners=best[best_score==max(best_score)]
    best_key=winners[0].copy()
    best_key[np.any(winners!=best_key,axis=0)]=-1
    out=[]
    for key in (best_key,start):
        key=key.copy(); key[~available]=-1
        release_it,support=release(key)
        out.append((key,release_it,support))
    return out


def practice():
    assert sha256(GEN.read_bytes()).hexdigest()=="0e8362a1d3405f2b1ed036ca605b7dd957fd65c1f2b3db0c33136d7f0e0d0aea"
    assert sha256(HERB.read_bytes()).hexdigest()=="db537b0033dd2c04eabde24e96886e4ed6885740c2a561f04ceb0266785f727f"
    seed=KEY.read_bytes();assert sha256(seed).hexdigest()==(OUT/"seed_sha256.txt").read_text().strip()
    unit,logs,cut,n=reference()
    stock=np.ones(26,dtype=int)
    for _ in range(28):stock[np.argmax(unit/stock)]+=1
    rows=[]
    for j,(ident,text) in enumerate(offers()):
        rand=np.random.default_rng(int.from_bytes(hmac.digest(seed,str(j).encode(),"sha256"),"big"))
        if j>=4:text=np.concatenate([rand.permutation(part) for part in (text[:204],text[204:272],text[272:])])
        key=rand.permutation(np.repeat(np.arange(26),stock))
        cipher=np.array([rand.choice(np.where(key==l)[0]) for l in text])
        prefix=cipher[:272]
        anchors=[int(k) for k,_ in Counter(prefix).most_common(3)]
        grade=~np.isin(cipher[272:],anchors)
        values=key[anchors];wrong=np.roll(values,1)
        if np.any(values==wrong):wrong=(values+1)%26
        rec=dict(address=ident,kind="present" if j<4 else "source_free",eligible=int(grade.sum()),
                 anchor_excluded=int((~grade).sum()),prefix_types=len(set(prefix)),calls={})
        for name,table in (("no_anchors",{}),("three",dict(zip(anchors,values))),("wrong",dict(zip(anchors,wrong)))):
            locks=solve(prefix,table,unit,logs,cut,stock)
            for reader,(locked,release,support) in zip(("context","frequency"),locks):
                v=locked[cipher[272:][grade]]
                called=(v>=0)&release
                correct=(v==text[272:][grade])&called
                rec["calls"][name+"/"+reader]=dict(release=release,correct=int(correct.sum()),
                    wrong=int((called&~correct).sum()),abstain=int((~called).sum()),validation_support=support)
        rows.append(rec)
    return dict(rows=rows,cutoff=cut,threshold_chunks=n,calibration_works=1,source="invented keys only")


if __name__=="__main__":
    run(OUT,"practice",practice,cpu_cap=180)
