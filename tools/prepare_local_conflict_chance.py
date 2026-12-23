"""Full-size invented conversion and split/role rehearsal for whole-word placement."""
from collections import Counter
from pathlib import Path
import gzip
import hashlib
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import run_local_conflict_chance as runner, check_local_conflict_chance as checks


def prepare():
    base=Path(runner.OWN);base.mkdir(parents=True,exist_ok=True)
    folds,split={},{};counts=Counter()
    compressed=base/"source.jsonl.gz"
    with compressed.open("xb") as fd,gzip.GzipFile(fileobj=fd,mode="wb",mtime=0) as f:
        for witness,ng,nr,nw in (("ZL",43,682,5000),("IT",45,1575,12676)):
            j=int(witness=="IT")
            shared=checks.make_records(679,(4968,5023)[j],"organized")
            groups={}
            for i,r in enumerate(shared):
                g="g"+str(i%43);groups.setdefault(g,[]).append((g+"r",str(i),r["words"]))
            others=nr-679;remainder=nw-(4968,5023)[j]
            for i in range(others):
                g="g"+str(i%ng)
                groups.setdefault(g,[]).append((g+"r",witness+str(i),("zzzzzzzzzzz",)*(remainder//others+int(i<remainder%others))))
            fold={g:int(g[1:])%5 for g in groups};folds.update(fold)
            for g,rows in sorted(groups.items()):
                for i,(p,key,ws) in enumerate(rows):
                    split[g]=dict(split="train",pages=[p])
                    locus=p+"."+key
                    w=("first",*ws)
                    code=[["A1"]*len(word) for word in w]
                    spans=[[dict(start=j,end=j+1,code="A1",rule_line=1) for j in range(len(word))] for word in w]
                    for policy in ("strict-v1","uncertain-split-v1","uncertain-join-v1"):
                        row=dict(source=witness,source_sha256=runner.source.projection.SOURCE_INFO[witness][1],
                                 alphabet=runner.source.projection.SOURCE_INFO[witness][0],
                                 view=witness+"|"+policy,locus_id=locus,folio_group=g,fold=fold[g],split="train",
                                 source_line_start=i+1,source_line_end=i+1,span_coordinates="policy-normalized token codepoint offsets")
                        if policy=="strict-v1":row.update(tokens=w,units=code,spans=spans)
                        f.write(runner.encode(row)+b"\n");counts[row["view"]]+=1
            for policy in ("uncertain-split-v1","uncertain-join-v1"):
                view=witness+"|"+policy
                while counts[view]<runner.source.POLICY_COUNTS[view]:
                    row.update(view=view)
                    f.write(runner.encode(row)+b"\n");counts[view]+=1
    assert counts==runner.source.POLICY_COUNTS
    runner.write(base/"split.json",split);runner.write(base/"folds.json",dict(folds=folds))
    names=[runner.OWN+"/split.json",runner.OWN+"/folds.json"]
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    runner.write(base/"spec.json",dict(source=compressed.as_posix(),sha256=sha(compressed),
                 metadata=names,meta_hashes=[sha(p) for p in names],bindings={},out=runner.OWN+"/output"))


if __name__=="__main__":prepare()
