"""One registered full-volume invented power challenge, with complete known truth."""
import hashlib
import json
import time
from collections import Counter
from math import fsum,log
from pathlib import Path
from random import Random
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.models import branching_relatives as model
from tools.E2211 import estimate

OUT=ROOT/"results/preparation/20261123_branching_relatives"
UNITS=tuple("abcdefghijklmnopqrstuvwxyz")+("ab","cd","ef","gh")
VOCAB=["x"+f+"x"+f+u+"n" for f in "ijklmnop" for u in UNITS[-4:]]


def page(layout,g):
    rng=Random(22445000+1000*layout+g)
    total=(4968,5023)[layout]
    return [[rng.choice(VOCAB) for _ in range(7+int(i<total-7*679))] for i in range(g,679,43)]


def group_truth(layout,law_index,g,kind):
    base=page(layout,g)
    law=model.LAWS[law_index]
    theta=0 if law=="BAG" else log(16)
    words=model.generate(base,kind,theta,law,22446000+100000*layout+1000*law_index+g)
    observed,hist=model.observe(words,kind)
    return words,observed,hist


def run():
    started=time.monotonic()
    OUT.mkdir(parents=True,exist_ok=True)
    packet={}
    kind=model.relation(UNITS)
    with (OUT/"progress.jsonl").open("x",encoding="utf8") as journal:
        for layout in range(2):
            for law_index,truth in enumerate(model.LAWS):
                groups={g:group_truth(layout,law_index,g,kind) for g in range(43)}
                folds={}
                for fold in range(5):
                    fit=Counter()
                    for g,(_,_,hist) in groups.items():
                        if g%5!=fold:fit.update(hist)
                    folds[fold]=model.strength(fit)
                book={}
                for g,(words,ledger,_) in groups.items():
                    n=sum(map(len,words))
                    entry=dict(n=n,records=len(words),responsive=sum(r["responsive"] for r in ledger),
                               seed=22446000+100000*layout+1000*law_index+g,
                               text_sha256=hashlib.sha256(json.dumps(words).encode()).hexdigest())
                    for label,theta in (("fitted",folds[g%5]),("known",0 if truth=="BAG" else log(16))):
                        scores=[model.score(line,theta) for line in ledger]
                        entry[label]={m:fsum(s[m] for s in scores)/log(2) for m in model.LAWS}
                    entry["observed_moments"]=[sum(values) for values in zip(*(model.moments(line,kind) for line in words))]
                    book[str(g)]=entry
                assert sum(e["n"] for e in book.values())==(4968,5023)[layout] and sum(e["records"] for e in book.values())==679
                assessments={}
                for label in ("fitted","known"):
                    vals={g:(e[label]["TREE"]-e[label]["INDEPENDENT"])/e["n"] for g,e in book.items()}
                    assessments[label]=estimate(vals,2244100,.005)
                info=sum(e["responsive"] for e in book.values())
                ng=sum(e["responsive"]>0 for e in book.values())
                status=assessments["fitted"]["status"]
                success=(status not in ("POSITIVE","NEGATIVE") if truth=="BAG" else
                         info>=100 and ng>=15 and status==("POSITIVE" if truth=="TREE" else "NEGATIVE"))
                packet[f"{layout}_{truth}"]=dict(groups=book,strength=folds,assessments=assessments,
                    responsive_positions=info,responsive_groups=ng,passes=success)
                rec=dict(layout=layout,truth=truth,status=status,mean=assessments["fitted"]["mean"],
                         known_mean=assessments["known"]["mean"],responsive=info,groups=ng,passes=success)
                journal.write(json.dumps(rec)+"\n");journal.flush();print(json.dumps(rec),flush=True)
                assert time.monotonic()-started < 900
    decision="CONTINUE_TO_FULL_QUALIFICATION" if all(v["passes"] for v in packet.values()) else "PARK_DESIGN_SENSITIVITY"
    with (OUT/"challenge.json").open("x",encoding="utf8") as f:
        json.dump(dict(cases=packet,decision=decision,seconds=time.monotonic()-started,native_reads=0),f,indent=2,sort_keys=True)
    print(decision,flush=True)


if __name__=="__main__":
    run()
