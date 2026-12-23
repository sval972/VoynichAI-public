"""Invent a positive reference and layout with or without eligible adjacent words."""
from pathlib import Path
import gzip
import hashlib
import json

ROOT=Path(__file__).resolve().parents[1]
for tag in ("detectable","no_edges"):
    out=ROOT/"results/preparation/20261123_key_power"/tag
    out.mkdir(parents=True,exist_ok=False)
    ledger=[]
    split={}
    folds={}
    views={v:[] for v in ("ZL_EVA","IT_EVA")}
    natural=[]
    for i in range(15):
        g="f"+str(i+1)
        p=g+"r"
        split[g]=dict(split="train",pages=[p])
        folds[g]=i%5
        for j in range(100):
            stem="st"+chr(97+j%25)
            state=j//25%2
            # Opposed local conventions provide non-tied manuscript forecasts with poor transfer.
            cue=1-state if i%5<2 else state
            words=["pre"+"xy"[cue],stem+"ab"[state]] if tag=="detectable" else [stem+"ab"[state]]
            k=p+"."+str(j+1)
            ledger.append(dict(group=g,key=[p,k],words=words,disposition="ACCEPT"))
            for v in views:
                views[v].append(dict(group=g,page=p,locus=k,text=" ".join(words)))
    for j in range(18000):
        stem="st"+chr(97+j%25)
        state=j//25%2
        natural.append("# sent_id = s"+str(j))
        for i,w in enumerate(("init","pre"+"xy"[state],stem+"ab"[state])):
            natural.append("\t".join((str(i+1),w,w,"X","_","_","0","dep","_","_")))
        natural.append("")
    profile=dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",protected_access=False,
                 views={v:dict(frames=r) for v,r in views.items()})
    hashes=[]
    for i,(name,value) in enumerate((("ledger.gz",ledger),("profile.gz",profile),("split.json",split),
                                     ("folds.json",dict(folds=folds)),("historical.conllu",natural))):
        raw=(("\n".join(value)+"\n").encode() if i==4 else json.dumps(value).encode())
        data=gzip.compress(raw,mtime=0) if i<2 else raw
        (out/name).write_bytes(data)
        hashes.append(hashlib.sha256(raw if i==0 else data).hexdigest())
    (out/"hashes.json").write_text(json.dumps(hashes))
