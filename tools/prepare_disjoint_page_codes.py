"""Invent two alternating dictionaries and an inventory with forced state equality."""
import gzip,hashlib,json,random
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
for tag in ("page_style","noise"):
    base=ROOT/"results/preparation/20261123_disjoint_page_codes_balanced"/tag
    base.mkdir(parents=True,exist_ok=False)
    ledger=[]
    frames={v:[] for v in ("ZL_EVA","IT_EVA")}
    split,folds={},{}
    for i in range(30):
        g=f"f{i+1}"
        p=g+"r"
        folds[g]=i%5
        split[g]=dict(split="train",pages=[p])
        for j in range(32):
            k=p+"."+str(j+1)
            rng=random.Random(22990000+i*50+j)
            ws=["".join(rng.choices("ABCDE",weights=[12 if z==(i//5)%5 else 3 for z in range(5)],k=rng.choice((3,4,5,6)))) for _ in range(7)]
            convert=dict(A="ba",B="k",C="t",D="l",E="o")
            ys=["".join(convert[c] for c in w) for w in ws]
            if tag=="noise": ys=["".join(rng.choices("baktlo",k=len(w))) for w in ys]
            ledger.append(dict(group=g,key=[p,k],disposition="ACCEPT",words=ws))
            for v in frames:
                frames[v].append(dict(group=g,page=p,locus=k,text=" ".join(ys)))
    profile=dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",protected_access=False,views={v:dict(frames=r) for v,r in frames.items()})
    hashes=[]
    for i,(name,value) in enumerate(zip(("ledger.gz","profile.gz","split.json","folds.json"),(ledger,profile,split,dict(folds=folds)),strict=True)):
        raw=json.dumps(value).encode()
        data=gzip.compress(raw,mtime=0) if i<2 else raw
        (base/name).write_bytes(data)
        hashes.append(hashlib.sha256(raw if i==0 else data).hexdigest())
    (base/"hashes.json").write_text(json.dumps(hashes))
