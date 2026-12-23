"""Owned source/layout checks with genuinely formulaic and nonrepeating historical strings."""
import gzip,hashlib,json
from pathlib import Path
from itertools import product
ROOT=Path(__file__).resolve().parents[1]
words=["word"+"".join(t) for t in product("abcdefghij",repeat=4)]
for tag in ("formula","distinct"):
    out=ROOT/"results/preparation/20261123_private_lines"/tag
    out.mkdir(parents=True,exist_ok=False)
    ledger=[]
    views={v:[] for v in ("ZL_EVA","IT_EVA")}
    split,folds={},{}
    for i in range(15):
        g=f"f{i+1}"
        p=g+"r"
        split[g]=dict(split="train",pages=[p])
        folds[g]=i%5
        for j in range(3):
            k=p+"."+str(j+1)
            ws=words[i*15+j*5:i*15+j*5+5]
            ledger.append(dict(group=g,key=[p,k],words=[w.upper() for w in ws],disposition="ACCEPT"))
            for rows in views.values():
                rows.append(dict(group=g,page=p,locus=k,text=" ".join(ws)))
    profile=dict(protected_access=False,source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",views={v:dict(frames=r) for v,r in views.items()})
    hashes=[]
    for j,(name,value) in enumerate(zip(("ledger.gz","profile.gz","split.json","folds.json"),(ledger,profile,split,dict(folds=folds)),strict=True)):
        raw=json.dumps(value).encode()
        d=gzip.compress(raw,mtime=0) if j<2 else raw
        (out/name).write_bytes(d)
        hashes.append(hashlib.sha256(raw if j==0 else d).hexdigest())
    for lang in ("Latin","Gothic"):
        lines=[]
        for i in range(240):
            lines.append("# sent_id = "+lang+str(i))
            for j in range(12):
                w=words[(12*i+j)%3] if tag=="formula" else words[i*12+j]
                lines.append("\t".join((str(j+1),w,w,"X","_","_","0","dep","_","_")))
            lines.append("")
        raw=("\n".join(lines)+"\n").encode()
        (out/(lang+".conllu")).write_bytes(raw)
        hashes.append(hashlib.sha256(raw).hexdigest())
    (out/"hashes.json").write_text(json.dumps(hashes))
