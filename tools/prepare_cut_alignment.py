"""Invent alignment anchors and unequal segmentation with intact or displaced cuts."""
import gzip,hashlib,json,random
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
for tag in ("paired","offset"):
    base=ROOT/"results/preparation/20261123_cut_alignment"/tag
    base.mkdir(parents=True,exist_ok=False)
    ledger=[]
    frames={v:[] for v in ("ZL_EVA","IT_EVA")}
    split,folds={},{}
    for i in range(20):
        g=f"f{i+1}"
        p=g+"r"
        folds[g]=i%5
        split[g]=dict(split="train",pages=[p])
        for j in range(32):
            k=p+"."+str(j+1)
            ws=list("abcdef") if j==0 else ["aa","bbbbb","ccc","dddd","eeeeeee","ff","aaaaaa"]
            truth=ws[:]
            if j and tag=="paired":
                truth=["zzzz"+ws[0],ws[1]+ws[2],*ws[3:]]
            elif j:
                chars="".join(ws)
                cuts=[0,1,3,5,8,11,len(chars)]
                truth=[chars[a:b] for a,b in zip(cuts,cuts[1:])]
            ledger.append(dict(group=g,key=[p,k],disposition="ACCEPT",words=[w.upper() for w in ws]))
            for v in frames:
                frames[v].append(dict(group=g,page=p,locus=k,text=" ".join(truth)))
    profile=dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",protected_access=False,views={v:dict(frames=r) for v,r in frames.items()})
    hashes=[]
    for i,(name,value) in enumerate(zip(("ledger.gz","profile.gz","split.json","folds.json"),(ledger,profile,split,dict(folds=folds)),strict=True)):
        raw=json.dumps(value).encode()
        data=gzip.compress(raw,mtime=0) if i<2 else raw
        (base/name).write_bytes(data)
        hashes.append(hashlib.sha256(raw if i==0 else data).hexdigest())
    (base/"hashes.json").write_text(json.dumps(hashes))
