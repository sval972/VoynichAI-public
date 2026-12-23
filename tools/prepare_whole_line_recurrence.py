"""Invent exact repeated and unrelated long lines with independently changed word division."""
import gzip,hashlib,json,random
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
for tag in ("repeat","separate"):
    base=ROOT/"results/preparation/20261123_whole_line_rec"/tag
    base.mkdir(parents=True,exist_ok=False)
    ledger=[]
    frames={v:[] for v in ("ZL_EVA","IT_EVA")}
    split,folds={},{}
    def phrase(seed):
        rng=random.Random(seed)
        return ["".join(rng.choices("ABCDE",k=6)) for _ in range(6)]
    for i in range(20):
        g=f"f{i+1}"
        p=g+"r"
        folds[g]=i%5
        split[g]=dict(split="train",pages=[p])
        for j in range(14):
            k=p+"."+str(j+1)
            ws=list("ABCDE") if j==0 else phrase(42 if tag=="repeat" and i in (1,8) and j==1 else 10000+100*i+j)
            ledger.append(dict(group=g,key=[p,k],disposition="ACCEPT",words=ws))
            for v in frames:
                ys=[w.lower() for w in ws]
                if j%3==1:
                    ys=[ys[0][:2],ys[0][2:],*ys[1:]]
                frames[v].append(dict(group=g,page=p,locus=k,text=" ".join(ys)))
    profile=dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",protected_access=False,views={v:dict(frames=r) for v,r in frames.items()})
    hashes=[]
    for i,(name,value) in enumerate(zip(("ledger.gz","profile.gz","split.json","folds.json"),(ledger,profile,split,dict(folds=folds)),strict=True)):
        raw=json.dumps(value).encode()
        data=gzip.compress(raw,mtime=0) if i<2 else raw
        (base/name).write_bytes(data)
        hashes.append(hashlib.sha256(raw if i==0 else data).hexdigest())
    (base/"hashes.json").write_text(json.dumps(hashes))
