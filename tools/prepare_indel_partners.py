from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import random
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import run_indel_partners as runner


def main():
    for scenario in runner.CONTROL:
        base=Path(runner.PREP)/scenario
        base.mkdir(parents=True,exist_ok=False);(base/"qualification").mkdir()
        rng=random.Random(2251003)
        split={};folds={};records=[]
        graphs={v:{} for v in runner.study.VIEWS}
        for i in range(679):
            g=i%43
            group="invent"+chr(97+g//26)+chr(97+g%26);page=group+"r"
            split[group]=dict(split="train",pages=[page]);folds[group]=g%5
            part=rng.randrange(18);short=rng.randrange(2);long=rng.randrange(2)
            prefix="hh"+chr(97+part)+"t"
            a=prefix+"ab"[short]
            b=a+"x" if scenario=="forced" else prefix+("ab","ba")[short if scenario=="persistent" else long]
            record=dict(key=[page,"line"+str(i//43)],group=group,edges={},words={})
            for j,v in enumerate(runner.study.VIEWS):
                graph=graphs[v].setdefault(group,Counter())
                active=i<(371,390)[j]
                record["edges"][v]=[[a,b,1]] if active else []
                record["words"][v]=7+int(i<(4968,5023)[j]-7*679)
                if active:graph[a,b]+=1
            records.append(record)
        graphs={v:{g:[[a,b,n] for (a,b),n in sorted(book.items())] for g,book in gs.items()} for v,gs in graphs.items()}
        data=dict(role="DERIVED_TRAIN_MIXED_DICTIONARIES",scoped_split=split,records=records,
                  provenance=dict(edge_tables_sha256=runner.parent.study.signature(graphs)))
        source=base/"invented.json.gz"
        source.write_bytes(gzip.compress(json.dumps(data,sort_keys=True).encode(),mtime=0))
        save=runner.parent.local.previous.save
        save(base/"split.json",split);save(base/"folds.json",dict(folds=folds))
        files={base/"split.json",base/"folds.json",Path("tools/prepare_indel_partners.py"),
               Path("tests/test_indel_partners.py"),Path("experiments/20261123_INDEL_PARTNER_DECISION.md")}
        for module in list(sys.modules.values()):
            name=getattr(module,"__file__",None)
            if name:
                f=Path(name).resolve()
                if f.is_relative_to(ROOT) and f.suffix==".py" and f.is_file():files.add(f.relative_to(ROOT))
        save(base/"spec.json",dict(owned=True,scenario=scenario,only_margins=False,source=source.as_posix(),
             sha256=hashlib.sha256(source.read_bytes()).hexdigest(),out=(base/"qualification").as_posix(),
             metadata=[(base/f).as_posix() for f in ("split.json","folds.json")],
             bindings={f.as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in files}))


if __name__=="__main__":
    main()
