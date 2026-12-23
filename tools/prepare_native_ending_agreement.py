"""Native-shaped invented records with portable or coverage-dependent ending cues."""
import gzip
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
for tag in ("agreement","coverage"):
    base=ROOT/"results/preparation/20261123_native_endings"/tag
    base.mkdir(parents=True,exist_ok=False)
    split={}
    folds={}
    ledger=[]
    frames={v:[] for v in ("ZL_EVA","IT_EVA")}
    for i in range(15):
        g="f"+str(i+1)
        p=g+"r"
        split[g]=dict(split="train",pages=[p])
        folds[g]=i%5
        for j in range(100):
            stem="st"+chr(97+j%25)
            state=j//25%2
            k=p+"."+str(j+1)
            words=["pre"+"xy"[state],stem+"ab"[state]]
            ledger.append(dict(group=g,key=[p,k],disposition="ACCEPT",words=words))
            for v in frames:
                if tag=="coverage" and v=="ZL_EVA" and state:continue
                frames[v].append(dict(group=g,page=p,locus=k,text=" ".join(words)))
    profile=dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",protected_access=False,
                 views={v:dict(frames=r) for v,r in frames.items()})
    hashes=[]
    for i,(n,obj) in enumerate((("ledger.gz",ledger),("profile.gz",profile),("split.json",split),("folds.json",dict(folds=folds)))):
        data=json.dumps(obj).encode()
        payload=gzip.compress(data,mtime=0) if i<2 else data
        (base/n).write_bytes(payload)
        hashes.append(hashlib.sha256(data if i==0 else payload).hexdigest())
    (base/"hashes.json").write_text(json.dumps(hashes))
