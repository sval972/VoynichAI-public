"""Invent bilingual page inventories with real or absent leaf-specific terms."""
import gzip
import hashlib
import json
from itertools import product
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
vocab=["A"+"".join(t)+"A" for t in product("ABCD",repeat=5)]
for tag in ("paired","shared"):
    ledger,metadata=[],[]
    frames={v:[] for v in ("ZL_EVA","IT_EVA")}
    split,folds={},{}
    for i in range(32):
        g=f"f{i+1}"
        split[g]=dict(split="train",pages=[g+"r",g+"v"])
        folds[g]=i%5
        local=vocab[4*i:4*i+4]
        for side in "rv":
            p=g+side
            ws=list("ABCD")+local*3
            if tag=="shared" and side=="v":
                ws=list("ABCD")*4
            for j in range(2):
                k=p+"."+str(j+1)
                ledger.append(dict(group=g,key=[p,k],disposition="ACCEPT",words=ws))
                for v in frames:
                    frames[v].append(dict(group=g,page=p,locus=k,text=" ".join(w.lower() for w in ws)))
                for src in ("FG","ZL","IT"):
                    metadata.append(dict(source=src,folio_group=g,page=p,locus_id=k,split="train",
                                         source_sha256="invented",states=dict.fromkeys("HLI","known"),codes=dict(H="1",L="A",I="H")))
    profile=dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",protected_access=False,views={v:dict(frames=r) for v,r in frames.items()})
    base=ROOT/"results/preparation/20261123_cross_reading_leaf"/tag
    base.mkdir(parents=True,exist_ok=False)
    hashes=[]
    for i,(name,value) in enumerate(zip(("ledger.gz","profile.gz","split.json","metadata.gz","folds.json"),(ledger,profile,split,metadata,dict(folds=folds)),strict=True)):
        raw=b"\n".join(json.dumps(r).encode() for r in value) if i==3 else json.dumps(value).encode()
        data=gzip.compress(raw,mtime=0) if i in (0,1,3) else raw
        (base/name).write_bytes(data)
        hashes.append(hashlib.sha256(raw if i==0 else data).hexdigest())
    (base/"hashes.json").write_text(json.dumps(hashes))
