"""Build both complete invented execution paths without any native data."""
from pathlib import Path
import gzip,hashlib,json
ROOT=Path(__file__).resolve().parents[1]
for tag,words in (("star",["aa","a","ab","abc"]),("disjoint",["a","ab","abc","abcd"])):
    path=ROOT/"results/preparation/20261123_edit_capacity"/tag
    path.mkdir(parents=True,exist_ok=True)
    graph=[[*sorted((a,b),key=len),10] for a,b in zip(words,words[1:])]
    c=dict(components=[dict(edges=graph)],edges=3,total=30,lower=10,upper=10)
    case=dict(records=647,dictionary=dict(full=c,deletions={"invented"+str(i):c for i in range(43)}))
    d=dict(result=dict(matched={n:case for n in ("ZL_EVA","IT_EVA","FG_FSG")}))
    raw=gzip.compress(json.dumps(d,sort_keys=True).encode(),mtime=0)
    (path/"fixture.json.gz").write_bytes(raw)
    (path/"fixture.sha256").write_text(hashlib.sha256(raw).hexdigest())
