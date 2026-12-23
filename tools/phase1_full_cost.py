"""Cost and support on two invented long books with the published E2359 layout masks."""
import json
from hashlib import sha256
from pathlib import Path
from random import Random
from statistics import mean
import sys

from src.statistics.campaign_books import observation,ordered_pages,seed_for
from src.statistics.campaign_calibration import FIT,PANELS,support
from tools.campaign_known_book import measure
from tools.monitored_study_pass import run
from tools.phase1_novel_opportunity import count

BASE=Path("results/preparation/phase1/full_cost")


def make_book(kind):
    rng=Random({"finite":518106,"open":518107}[kind])
    stock=[a+b+c for a in ("a","ch","qo","sh","k","ot") for b in ("al","or","ed","aii")
           for c in ("n","dy","l","r")]
    book={}
    for page in ordered_pages():
        for ordinal in range(1,page["maximum"]+1):
            words=rng.choices(stock,k=rng.randint(6,12))
            if kind=="open":
                for j in range(len(words)):
                    if rng.random()<.18:
                        words[j]="".join(rng.choices("aeioklnrsty",k=rng.randint(4,8)))
            book[page["page"],ordinal]=words
    return book


def collect(kind,w):
    book=make_book(kind)
    book_hash=sha256(json.dumps(list(book.values()),separators=(",",":")).encode()).hexdigest()
    result=measure(book,w)
    groups=count(observation(book,w)[0])
    old=result["statistics"]
    new=dict(old)
    replacement={}
    for g,c in groups.items():
        gain,n=result["group_sums"][g][14]
        assert n==c["novel_junctions"]
        replacement[g]=gain/c["words"]
    new[14]=mean(replacement.values())
    omits=[]
    for i,values in enumerate(result["omissions"]):
        among=[v for g,v in replacement.items() if seed_for("uncertainty",g)%4!=i]
        omits.append(dict(original=values,joint={**values,14:mean(among)}))
    assert set(old)==set(range(1,28))
    check=json.loads(json.dumps(result))
    return dict(kind=kind,mask=w,book_sha256=book_hash,fit_indices=FIT,held_domains=PANELS,
                original=old,joint=new,omissions=omits,lines=result["lines"],openings=result["openings"],
                groups=result["groups"],words=sum(c["words"] for c in groups.values()),
                novel=sum(c["novel"] for c in groups.values()),partial_timing=result["seconds"],
                support_gates={k:support(check,w,v) for k,v in PANELS.items()},
                missing={k:{p:[j for j in sum(domains,()) if any(row[j] is None for row in rows)]
                            for p,domains in PANELS.items()} for k,rows in
                         (("original",[old,*[v["original"] for v in omits]]),
                          ("joint",[new,*[v["joint"] for v in omits]]))})


if __name__=="__main__":
    kind,w=sys.argv[1:]
    assert kind in ("finite","open") and w in ("ZL","IT")
    BASE.mkdir(parents=True,exist_ok=True)
    run(BASE,kind+"_"+w,lambda:collect(kind,w),cpu_cap=120)
