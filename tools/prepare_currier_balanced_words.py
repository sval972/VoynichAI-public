"""Write invented facing pages with adjacent and whole-word style preferences."""
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def prepare(tag):
    base = ROOT/"results/preparation/20261123_currier_balanced"/tag
    base.mkdir(parents=True,exist_ok=False)
    ledger,metadata = [],[]
    frames = {v:[] for v in ("ZL_EVA","IT_EVA")}
    split = {}
    folds = {}
    for n in range(1,21):
        g = "f"+str(n)
        folds[g]=((n-1)//2)%5
        split[g] = dict(split="train",pages=[g+"r",g+"v"])
        for side in "rv":
            style="A" if n%2 else "B"
            page = g+side
            for i in range(12):
                locus = page+"."+str(i+1)
                suffix=chr(99+i)+chr(110+(folds[g] if tag=="adjacent" else 0))
                first=("aa","bb") if style=="A" else ("ab","ba")
                if tag=="adjacent":
                    spellings=[w+suffix for w in first]
                else:
                    spellings=[w[0]+suffix+w[1] for w in first]
                pair=[*spellings,*spellings]
                ledger.append(dict(group=g,key=[page,locus],disposition="ACCEPT",words=pair))
                for view in frames:
                    frames[view].append(dict(group=g,page=page,locus=locus,text=" ".join(pair)))
                for src in ("ZL","IT","FG"):
                    metadata.append(dict(source=src,folio_group=g,page=page,locus_id=locus,split="train",
                                         source_sha256="invented",states=dict.fromkeys("HLI","known"),
                                         codes=dict(H="1",L=style,I="H")))
    profile = dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE", protected_access=False,
                   views={view:dict(frames=rows) for view,rows in frames.items()})
    hashes = []
    for i,(name,value) in enumerate(zip(("ledger.gz","profile.gz","split.json","metadata.gz"),
                                        (ledger,profile,split,metadata))):
        raw = b"\n".join(json.dumps(r).encode() for r in value) if i==3 else json.dumps(value).encode()
        data = raw if i==2 else gzip.compress(raw,mtime=0)
        (base/name).write_bytes(data)
        hashes.append(hashlib.sha256(raw if i==0 else data).hexdigest())
    body=json.dumps(dict(folds=folds)).encode()
    (base/"folds.json").write_bytes(body)
    hashes.append(hashlib.sha256(body).hexdigest())
    (base/"hashes.json").write_text(json.dumps(hashes))


if __name__=="__main__":
    for tag in ("adjacent","lexical"):
        prepare(tag)
