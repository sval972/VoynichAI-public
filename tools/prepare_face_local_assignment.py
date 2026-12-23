"""Invent a fixed divider and three incompatible readings of one literal fragment."""
import gzip,hashlib,json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
for tag in ("shared","local"):
    base=ROOT/"results/preparation/20261123_face_local_assignment"/tag
    base.mkdir(parents=True,exist_ok=False)
    ledger=[]
    frames={v:[] for v in ("ZL_EVA","IT_EVA")}
    split,folds={},{}
    for i in range(20):
        g=f"f{i+1}"
        folds[g]=i%5
        split[g]=dict(split="train",pages=[g+"r",g+"v"])
        for side in "rv":
            p=g+side
            for j in range(32):
                k=p+"."+str(j+1)
                middle = ("a","b") if side=="r" or tag=="shared" else ("c","d")
                ws=["x"+middle[(j//2+n)%2]+"y" for n in range(4)]
                ledger.append(dict(group=g,key=[p,k],disposition="ACCEPT",words=[w.upper() for w in ws]))
                for v in frames:
                    frames[v].append(dict(group=g,page=p,locus=k,text=" ".join(ws)))
    profile=dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",protected_access=False,views={v:dict(frames=r) for v,r in frames.items()})
    hashes=[]
    for i,(name,value) in enumerate(zip(("ledger.gz","profile.gz","split.json","folds.json"),(ledger,profile,split,dict(folds=folds)),strict=True)):
        raw=json.dumps(value).encode()
        data=gzip.compress(raw,mtime=0) if i<2 else raw
        (base/name).write_bytes(data)
        hashes.append(hashlib.sha256(raw if i==0 else data).hexdigest())
    (base/"hashes.json").write_text(json.dumps(hashes))
