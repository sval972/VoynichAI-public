"""Invent a fixed divider and three incompatible readings of one literal fragment."""
import gzip,hashlib,json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
for tag in ("clear","ambiguous"):
    base=ROOT/"results/preparation/20261123_inverse_spelling_choice"/tag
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
            if j<9:
                symbol="abcdefghx"[j]
                ws=[symbol,symbol]
            else:
                ws=list("gaxbcefh") if j%2 else ["g","axb","abc","ac","h"]
            ledger.append(dict(group=g,key=[p,k],disposition="ACCEPT",words=[w.upper() for w in ws]))
            for v in frames:
                def convert(w):
                    if tag=="clear":
                        return w
                    return "".join(("ab" if c=="x" else "a" if c=="c" else c) if v=="ZL_EVA"
                                   else ("p" if c in "ba" else c) for c in w)
                frames[v].append(dict(group=g,page=p,locus=k,text=" ".join(map(convert,ws))))
    profile=dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",protected_access=False,views={v:dict(frames=r) for v,r in frames.items()})
    hashes=[]
    for i,(name,value) in enumerate(zip(("ledger.gz","profile.gz","split.json","folds.json"),(ledger,profile,split,dict(folds=folds)),strict=True)):
        raw=json.dumps(value).encode()
        data=gzip.compress(raw,mtime=0) if i<2 else raw
        (base/name).write_bytes(data)
        hashes.append(hashlib.sha256(raw if i==0 else data).hexdigest())
    (base/"hashes.json").write_text(json.dumps(hashes))
