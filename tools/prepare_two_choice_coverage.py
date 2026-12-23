"""Invented 679-record fixture with opposite local and pairwise consistency costs."""
from collections import Counter,defaultdict
from pathlib import Path
import sys,json,hashlib,gzip
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import run_two_choice_coverage as run


def prepare(name):
    base=Path(run.PREP)/name;base.mkdir(parents=True,exist_ok=False)
    split={};records=[];books={v:defaultdict(Counter) for v in run.previous.study.local.VIEWS}
    targets=[371,390];used=[0,0]
    for i in range(679):
        g="g"+str(i%43);page=g+"r";split[g]=dict(split="train",pages=[page])
        rec=dict(key=[page,"line"+str(i)],group=g,edges={},words={})
        for j,v in enumerate(books):
            if used[j]+2<=targets[j]:
                k=(i//43+i%43)%3 if name=="reject" else ([0]*8+[1]*8+[2,3])[(i//43+i%43)%18]
                center,leaf=[("aab","aa"),("abb","bb"),("cab","cb"),("abd","ad")][k]
                edges=[("ab",center),(leaf,center)]
            elif used[j]<targets[j]:edges=[("m","mm")]
            else:edges=[]
            rows=[[a,b,1] for a,b in sorted(edges)]
            rec["edges"][v]=rows;rec["words"][v]=max(2,len(edges)+1)
            books[v][g].update(edges);used[j]+=len(edges)
        records.append(rec)
    assert used==targets
    rebuilt={v:{g:[[a,b,n] for (a,b),n in sorted(c.items())] for g,c in by.items()} for v,by in books.items()}
    packet=dict(role="DERIVED_TRAIN_MIXED_DICTIONARIES",records=records,scoped_split=split,
                provenance=dict(edge_tables_sha256=run.previous.study.signature(rebuilt)))
    f=base/"source.json.gz"
    with f.open("xb") as w:w.write(gzip.compress(json.dumps(packet,sort_keys=True).encode(),mtime=0))
    run.save(base/"split.json",split)
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    run.save(base/"spec.json",dict(source=f.as_posix(),sha256=sha(f),split=(base/"split.json").as_posix(),
             split_sha256=sha(base/"split.json"),out=(base/"output").as_posix(),expected="TWO_CHOICE_NINETY_EXCLUDED" if name=="reject" else "UNIVERSAL_TWO_CHOICE_NINETY",bindings={}))


if __name__=="__main__":
    for scenario in ("rescue","reject"):prepare(scenario)
