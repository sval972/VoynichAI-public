"""Invent EVA words with reversible compounds for the position intervention."""
import gzip
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
for tag in ("grouped","flat"):
    out=ROOT/"results/preparation/20261123_currier_units"/tag
    out.mkdir(parents=True,exist_ok=False)
    roster=[]
    frames={v:[] for v in ("ZL_EVA","IT_EVA")}
    for i in range(20):
        g="f"+str(i+1)
        style="A" if i%2==0 else "B"
        for j in range(20):
            p=g+"r"
            locus=p+"."+str(j+1)
            roster.append([g,p,locus,style])
            vocab=["chd","dsh","shd","dch"] if style=="A" or tag=="flat" else ["chd","dsh"]
            words=[vocab[(j+r)%len(vocab)] for r in range(8)]
            for view in frames:
                frames[view].append(dict(group=g,page=p,locus=locus,text=" ".join(words)))
    profile=dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",protected_access=False,
                 views={v:dict(frames=r) for v,r in frames.items()})
    hashes=[]
    for filename,obj in (("profile.gz",profile),("roster.gz",dict(common_group_page_locus_style=roster))):
        raw=gzip.compress(json.dumps(obj).encode(),mtime=0)
        (out/filename).write_bytes(raw)
        hashes.append(hashlib.sha256(raw).hexdigest())
    (out/"hashes.json").write_text(json.dumps(hashes))
