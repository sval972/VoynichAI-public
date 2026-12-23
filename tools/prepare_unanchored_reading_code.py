"""Invent productive, context-sensitive and opaque cross-notation pairs."""
import gzip
import hashlib
import json
from itertools import product
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
alphabet="ABCD"
training=["".join(s) for n in (1,2,3) for s in product(alphabet,repeat=n)]
for tag in ("code","context","opaque"):
    out=ROOT/"results/preparation/20261123_reading_code"/tag
    out.mkdir(parents=True,exist_ok=False)
    ledger=[]
    frames={v:[] for v in ("ZL_EVA","IT_EVA")}
    split={}
    folds={}
    def render(word,v):
        if tag=="opaque":
            b=hashlib.sha256((v+word).encode()).digest()
            return "".join(chr(97+c%26) for c in b[:7])
        mapping=dict(A="a",B="be",C="co",D="d")
        if v=="IT_EVA":mapping["D"]="du"
        return "".join("x" if tag=="context" and j and word[j-1:j+1]=="BA" else mapping[c] for j,c in enumerate(word))
    for i in range(15):
        g="f"+str(i+1)
        p=g+"r"
        split[g]=dict(split="train",pages=[p])
        folds[g]=i%5
        novel=["BA"+"".join(alphabet[(x//4**j)%4] for j in range(4)) for x in range(12*i,12*i+12)]
        for j,word in enumerate(training+novel+novel):
            unequal=j>=len(training)+len(novel)
            k=p+"."+str(j+1)
            ws=[word,"BA"]
            ledger.append(dict(group=g,key=[p,k],words=ws,disposition="ACCEPT"))
            for v,r in frames.items():
                ys=[render(w,v) for w in ws]
                if unequal:
                    ys=[ys[0][:1],ys[0][1:],ys[1]]
                r.append(dict(group=g,page=p,locus=k,text=" ".join(ys)))
    profile=dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",protected_access=False,views={v:dict(frames=r) for v,r in frames.items()})
    hashes=[]
    for i,(name,obj) in enumerate((("ledger.gz",ledger),("profile.gz",profile),("split.json",split),("folds.json",dict(folds=folds)))):
        raw=json.dumps(obj).encode()
        data=gzip.compress(raw,mtime=0) if i<2 else raw
        (out/name).write_bytes(data)
        hashes.append(hashlib.sha256(raw if i==0 else data).hexdigest())
    (out/"hashes.json").write_text(json.dumps(hashes))
