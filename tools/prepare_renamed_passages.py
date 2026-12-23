"""Invent page-specific synonyms for repeated or scrambled passage templates."""
import gzip,hashlib,json,random
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
for tag in ("rekeyed","scrambled"):
    base=ROOT/"results/preparation/20261123_renamed_passages"/tag
    base.mkdir(parents=True,exist_ok=False)
    ledger=[]
    frames={v:[] for v in ("ZL_EVA","IT_EVA")}
    split,folds={},{}
    for i in range(12):
        g=f"f{i+1}"
        p=g+"r"
        folds[g]=i%5
        split[g]=dict(split="train",pages=[p])
        for j in range(7):
            k=p+"."+str(j+1)
            rng=random.Random(22990000+i*50+j)
            ws=[chr(97+i)+w for w in (["a","b","a","c","e","f"] if j%2==0 else ["c","b","a","b","g","h"])]
            if tag=="scrambled": rng.shuffle(ws)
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
