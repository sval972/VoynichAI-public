from pathlib import Path
import gzip,hashlib,json
ROOT=Path(__file__).resolve().parents[1]


def prepare(tag):
    base=ROOT/"results/preparation/20261123_leaf_returns_v2"/tag
    base.mkdir(parents=True,exist_ok=True)
    ledger=[]
    metadata=[]
    frames={v:[] for v in ("ZL_EVA","IT_EVA")}
    split={}
    for band in range(6):
        for j,c in enumerate("ab"):
            group="f"+str(8*band+j+1)
            split[group]=dict(split="train",pages=[group+"r",group+"v"])
            for side in "rv":
                page=group+side
                for i in range(2):
                    locus=page+"."+str(i+1)
                    stock=["w"+chr(97+k)+"z" for k in range(12)]
                    if i==0:
                        words=stock[:]
                    elif tag=="bursts":
                        words=[w for w in stock for _ in range(4)]
                    else:
                        words=stock*4
                    ledger.append(dict(group=group,key=[page,locus],disposition="ACCEPT",words=words))
                    for v in frames:
                        frames[v].append(dict(group=group,page=page,locus=locus,text=" ".join(words)))
                    for src in ("ZL","IT","FG"):
                        metadata.append(dict(source=src,folio_group=group,page=page,locus_id=locus,split="train",source_sha256="synthetic",
                                             states={k:"known" for k in "HLI"},codes=dict(H="1",L="A",I="H")))
    profile=dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",protected_access=False,views={v:dict(frames=r) for v,r in frames.items()})
    hashes=[]
    for i,(n,o) in enumerate(zip(("ledger.gz","profile.gz","split.json","metadata.gz"),(ledger,profile,split,metadata))):
        raw=b"\n".join(json.dumps(r).encode() for r in o) if i==3 else json.dumps(o).encode()
        data=gzip.compress(raw,mtime=0) if i!=2 else raw
        (base/n).write_bytes(data)
        hashes.append(hashlib.sha256(raw if i==0 else data).hexdigest())
    (base/"hashes.json").write_text(json.dumps(hashes))


if __name__=="__main__":
    for tag in ("bursts","cycle"):prepare(tag)
