"""Paired but unordered page inventories with equal marginal fitting vocabulary counts."""
from collections import defaultdict
from itertools import product
from pathlib import Path
import gzip,hashlib,json,random

ROOT=Path(__file__).resolve().parents[1]
stock=list("ABCD")+["".join(t) for t in product("ABCD",repeat=2)]
rng=random.Random(2292)
pages=defaultdict(list)
for fold in range(5):
    for w in stock:
        counts=list(range(5))
        rng.shuffle(counts)
        for j,n in enumerate(counts):
            pages[fold*5+j].extend([w]*n)
unique=["".join(t) for t in product("ABCD",repeat=6)]
for tag in ("code","opaque"):
    out=ROOT/"results/preparation/20261123_bag_reading"/tag
    out.mkdir(parents=True,exist_ok=False)
    ledger=[]
    frames={v:[] for v in ("ZL_EVA","IT_EVA")}
    split,folds={},{}
    def convert(w):
        if tag=="opaque":
            return "".join(chr(97+n%26) for n in hashlib.sha256(w.encode()).digest()[:8])
        return "".join({"A":"x","B":"ab","C":"c","D":"yy"}[c] for c in w)
    for i in range(25):
        group="f"+str(i+1)
        page=group+"r"
        split[group]=dict(split="train",pages=[page])
        folds[group]=i//5
        words=pages[i]+unique[i*10:(i+1)*10]
        random.Random(i).shuffle(words)
        for j in range(0,len(words),4):
            k=page+"."+str(j+1)
            ws=words[j:j+4]
            ledger.append(dict(group=group,key=[page,k],words=ws,disposition="ACCEPT"))
            for records in frames.values():
                records.append(dict(group=group,page=page,locus=k,text=" ".join(convert(w) for w in ws)))
    profile=dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",protected_access=False,views={v:dict(frames=r) for v,r in frames.items()})
    hashes=[]
    for i,(name,value) in enumerate(zip(("ledger.gz","profile.gz","split.json","folds.json"),(ledger,profile,split,dict(folds=folds)),strict=True)):
        raw=json.dumps(value).encode()
        data=gzip.compress(raw,mtime=0) if i<2 else raw
        (out/name).write_bytes(data)
        hashes.append(hashlib.sha256(raw if i==0 else data).hexdigest())
    (out/"hashes.json").write_text(json.dumps(hashes))
