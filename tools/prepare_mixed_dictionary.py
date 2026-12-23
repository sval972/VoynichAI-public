"""Construct complete conflicting and reading-selection-rescuable TRAIN projections."""
import gzip
import hashlib
import json
from pathlib import Path
import sys
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import run_mixed_dictionary as runner


def build():
    for name in runner.CONTROLS:
        base=Path(runner.PREP)/name
        base.mkdir(parents=True,exist_ok=False)
        (base/"qualification").mkdir()
        records=[]
        split={}
        graphs={v:{} for v in runner.study.local.VIEWS}
        for i in range(679):
            g=i%43
            label=chr(97+g//26)+chr(97+g%26)
            group="invent"+label
            page=group+"r"
            split[group]=dict(split="train",pages=[page])
            forms=["hh"+label+"t"+"x"*k for k in range(4)]
            t=i//43
            edges={}
            words={}
            for j,v in enumerate(runner.study.local.VIEWS):
                if name=="incompatible":
                    k=t%3
                    n=1+int(j==1 and i%5==0)
                else:
                    k=((0,2,1,0),(0,2,0,1))[j][t%4]
                    n=1
                a,b=forms[k:k+2]
                edges[v]=[[a,b,n]]
                words[v]=n+1
                graphs[v].setdefault(group,Counter())[a,b]+=n
            records.append(dict(key=[page,"line"+str(t)],group=group,edges=edges,words=words))
        book={v:{g:[[a,b,n] for (a,b),n in sorted(row.items())] for g,row in by.items()} for v,by in graphs.items()}
        src=dict(role="DERIVED_TRAIN_LOCAL_DICTIONARY",records=records,provenance=dict(edge_tables_sha256=runner.study.signature(book)))
        path=base/"invented.json.gz"
        path.write_bytes(gzip.compress(json.dumps(src,sort_keys=True).encode(),mtime=0))
        runner.local.previous.save(base/"split.json",split)
        files={base/"split.json",Path("tools/prepare_mixed_dictionary.py"),Path("tests/test_mixed_dictionary.py"),
               Path("experiments/20261123_MIXED_DICTIONARY_DECISION.md")}
        for mod in list(sys.modules.values()):
            f=getattr(mod,"__file__",None)
            if f:
                p=Path(f).resolve()
                if p.is_relative_to(ROOT) and p.suffix==".py" and p.is_file():
                    files.add(p.relative_to(ROOT))
        bind={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
        runner.local.previous.save(base/"spec.json",dict(owned=True,scenario=name,source=path.as_posix(),
              sha256=hashlib.sha256(path.read_bytes()).hexdigest(),out=(base/"qualification").as_posix(),
              split=(base/"split.json").as_posix(),bindings=bind))


if __name__=="__main__":
    build()
