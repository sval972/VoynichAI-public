"""Write invented facing pages with two possible identities and prescribed context information."""
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def prepare(tag):
    base = ROOT/"results/preparation/20261123_hidden_context"/tag
    base.mkdir(parents=True,exist_ok=False)
    ledger,metadata = [],[]
    frames = {v:[] for v in ("ZL_EVA","IT_EVA")}
    split = {}
    words = ["w"+c+c+"z" for c in "abcdefghijklmnop"]
    words.sort(key=lambda w: hashlib.sha256(("E2274/pair/"+w).encode()).digest())
    for n in range(1,17):
        g = "f"+str(n)
        split[g] = dict(split="train",pages=[g+"r",g+"v"])
        for side in "rv":
            page = g+side
            for i,w in enumerate(words):
                locus = page+"."+str(i+1)
                if tag=="direction":
                    aa,bb="p"*(2+i//2),"q"*(2+i//2)
                    pair = [aa,w,bb] if i%2==0 else [bb,w,aa]
                elif tag=="bag":
                    pair = ["p"*(i+2),w,"p"*(i+2)]
                else:
                    pair = ["pp",w,"qq"]
                ledger.append(dict(group=g,key=[page,locus],disposition="ACCEPT",words=pair))
                for view in frames:
                    frames[view].append(dict(group=g,page=page,locus=locus,text=" ".join(pair)))
                for src in ("ZL","IT","FG"):
                    metadata.append(dict(source=src,folio_group=g,page=page,locus_id=locus,split="train",
                                         source_sha256="invented",states=dict.fromkeys("HLI","known"),
                                         codes=dict(H="1",L="A",I="H")))
    profile = dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE", protected_access=False,
                   views={view:dict(frames=rows) for view,rows in frames.items()})
    hashes = []
    for i,(name,value) in enumerate(zip(("ledger.gz","profile.gz","split.json","metadata.gz"),
                                        (ledger,profile,split,metadata))):
        raw = b"\n".join(json.dumps(r).encode() for r in value) if i==3 else json.dumps(value).encode()
        data = raw if i==2 else gzip.compress(raw,mtime=0)
        (base/name).write_bytes(data)
        hashes.append(hashlib.sha256(raw if i==0 else data).hexdigest())
    (base/"hashes.json").write_text(json.dumps(hashes))


if __name__=="__main__":
    for tag in ("direction","bag","uninformative"):
        prepare(tag)
