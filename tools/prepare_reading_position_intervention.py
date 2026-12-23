"""Build two invented full-path checks for a transcription intervention."""
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for tag in ("merger","identity"):
    ledger, metadata = [], []
    frames = {view:[] for view in ("ZL_EVA","IT_EVA")}
    split, folds = {}, {}
    for i in range(24):
        g = f"f{i+1}"
        page = g+"r"
        style = "AB"[i%2]
        split[g] = dict(split="train",pages=[page])
        folds[g] = i%5
        for j in range(8):
            words = ["A","B",*(["AA","BB"]*10 if style=="A" else ["AB"]*20)]
            locus = f"{page}.{j+1}"
            ledger.append(dict(group=g,key=[page,locus],disposition="ACCEPT",words=words))
            for view in frames:
                target = [w.lower().replace("b","a") if tag=="merger" else w.lower() for w in words]
                frames[view].append(dict(group=g,page=page,locus=locus,text=" ".join(target)))
            for src in ("FG","ZL","IT"):
                metadata.append(dict(source=src,folio_group=g,page=page,locus_id=locus,split="train",
                                     source_sha256="invented",states={"L":"known"},codes={"L":style}))
    profile = dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",protected_access=False,
                   views={v:dict(frames=r) for v,r in frames.items()})
    base = ROOT/"results/preparation/20261123_position_intervention"/tag
    base.mkdir(parents=True,exist_ok=False)
    hashes = []
    for i,(name,value) in enumerate(zip(("ledger.gz","profile.gz","split.json","metadata.gz","folds.json"),
                                         (ledger,profile,split,metadata,dict(folds=folds)),strict=True)):
        raw = b"\n".join(json.dumps(r).encode() for r in value) if i==3 else json.dumps(value).encode()
        data = gzip.compress(raw,mtime=0) if i in (0,1,3) else raw
        (base/name).write_bytes(data)
        hashes.append(hashlib.sha256(raw if i==0 else data).hexdigest())
    (base/"hashes.json").write_text(json.dumps(hashes))
