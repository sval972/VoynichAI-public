from pathlib import Path
import gzip,hashlib,json
ROOT=Path(__file__).resolve().parents[1]


def make(name):
    base=ROOT/"results/preparation/20261123_triple_rank"/name
    base.mkdir(parents=True,exist_ok=True)
    frames={v:[] for v in ("ZL_EVA","IT_EVA")}
    ledger=[]
    split={}
    for g in range(23):
        group=f"f{g+1}"
        page=group+"r"
        split[group]=dict(split="train",pages=[page])
        for i in range(10):
            k=page+"."+str(i+1)
            z=["aaaa","aaab","aaba","aabb"] if i%2==0 else ["zzzz","zzzy","zzyz","zzyy"]
            other=z if name=="stable" else ["pppp","xxxx","xxxy","pppq"]
            fg=[w.upper() for w in other]
            if i==9 and g==0:fg=fg[:2]
            for v,ws in zip(frames,(z,z)):
                frames[v].append(dict(group=group,page=page,locus=k,text=" ".join(ws)))
            ledger.append(dict(key=[page,k],group=group,disposition="ACCEPT",words=fg))
    profile=dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",protected_access=False,views={v:dict(frames=r) for v,r in frames.items()})
    hashes=[]
    for i,(p,obj) in enumerate(zip(("ledger.gz","profile.gz","split.json"),(ledger,profile,split))):
        data=json.dumps(obj,sort_keys=True).encode()
        raw=gzip.compress(data,mtime=0) if i<2 else data
        (base/p).write_bytes(raw)
        hashes.append(hashlib.sha256(data if i==0 else raw).hexdigest())
    (base/"hashes.json").write_text(json.dumps(hashes))


if __name__=="__main__":
    for name in ("stable","discordant"):make(name)
