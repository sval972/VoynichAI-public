"""Summarize and archive the single completed funded replay; consume sealed scores only."""
from collections import Counter
import csv
from hashlib import sha256
import json
from math import comb, fsum, log
from pathlib import Path
from shutil import copyfile

ROOT=Path("results/preparation/phase1/actual_line_geometry")
SRC=Path("tmp/paired_law_funded_20261213")/ROOT
DEST=ROOT/"funded_20261213"


def interval(k,n,alpha=.05):
    def lower(x):
        if not x:return 0.
        lo,hi=0.,1.
        for _ in range(55):
            p=(lo+hi)/2
            tail=fsum(comb(n,j)*p**j*(1-p)**(n-j) for j in range(x,n+1))
            if tail>alpha/2:hi=p
            else:lo=p
        return (lo+hi)/2
    return [lower(k),1-lower(n-k)]


def summarize(rr):
    counts=Counter()
    for v in rr:
        a,b=v["IT"],v["ZL"]
        counts["same_admission"]+=a["call"] is not None and a["call"]==b["call"]
        counts["joint"]+=a["pass20"] and b["pass20"] and a["call"]==b["call"]
        for w,x in v.items():
            counts[w+"_admitted"]+=x["call"] is not None
            counts[w+"_pass20"]+=x["pass20"]
            counts[w+"_"+x["reason"]]+=1
    return dict(n=len(rr),**counts)


def main():
    dest=DEST
    dest.mkdir(exist_ok=False)
    pins={}
    for rel in ["checkpoint_match.json",*["paired_law_practice/"+x for x in ("decision.json","historical.json","invented.jsonl")],
                *["paired_law_resources/"+x for x in ("practice.started","practice.json","practice.resources.json")]]:
        f=dest/rel
        f.parent.mkdir(exist_ok=True)
        copyfile(SRC/rel,f)
        pins[rel]=sha256(f.read_bytes()).hexdigest()
        assert pins[rel]==sha256((SRC/rel).read_bytes()).hexdigest()
    load=lambda name:json.loads((dest/name).read_bytes())
    assert not (SRC/"paired_law_resources/practice.fault.json").exists()
    h=load("paired_law_practice/historical.json")
    dec=load("paired_law_practice/decision.json")
    gen=[json.loads(s) for s in (dest/"paired_law_practice/invented.jsonl").read_bytes().splitlines()]
    assert [r["trial"] for r in gen]==list(range(100)) and len(h)==32
    assert (dest/"paired_law_practice/invented.jsonl").read_bytes().startswith((ROOT/"paired_law_practice/invented.jsonl").read_bytes())
    assert (dest/"paired_law_practice/historical.json").read_bytes()==(ROOT/"paired_law_practice/historical.json").read_bytes()
    historical={}
    for a,arm in sorted({(r["author"],r["arm"]) for r in h}):
        rs=[r for r in h if (r["author"],r["arm"])==(a,arm)]
        historical[a+"/"+arm]=summarize([r["views"] for r in rs])
    invented={}
    for m in ("clean","distorted","copy"):
        group=[summarize([r["views"][m] for r in gen if r["trial"]%2==i]) for i in (0,1)]
        bands=[interval(r["joint"],r["n"],.025) for r in group]
        invented[m]=dict(all_trials=summarize([r["views"][m] for r in gen]),strata=group,
                         stratum_intervals_95=[interval(r["joint"],50) for r in group],
                         equal_mixture_simultaneous_interval=[sum(b[j] for b in bands)/2 for j in (0,1)])
    with (dest/"historical_contributions.csv").open("x",newline="") as f:
        out=csv.writer(f)
        out.writerow(["author","arm","trial","view","sheet","call","status","pass_whole_view",
                      "external_minus_copy","external_minus_trigram","external_minus_unigram","external_minus_other"])
        for r in h:
            for w,x in r["views"].items():
                prefix=[r["author"],r["arm"],r["trial"],w]
                suffix=[x["call"],x["reason"],x["pass20"]]
                out.writerow(prefix+["all"]+suffix+x.get("log_ratios",[None]*4))
                for row in x.get("sheets",[]):
                    own,*others=row["increment"]
                    out.writerow(prefix+[row["sheet"]]+suffix+[own-q for q in others])
    summary=dict(frozen_decision=dec,archive_sha256=pins,historical=historical,invented=invented,
                 historical_full_intervals_95={a:interval(v,4) for a,v in dec["historical"].items()},
                 negative_interval_95_if_iid=interval(dec["negative_calls"],24),
                 numerical_threshold_ties=sum(x==log(20) for r in h for v in r["views"].values() for x in v.get("log_ratios",[])))
    (dest/"summary.json").write_text(json.dumps(summary,indent=2))
    print(dec)
    for a,m in historical.items():print(a,m["n"],m["same_admission"],m["joint"])
    for m,r in invented.items():print(m,r["all_trials"],r["equal_mixture_simultaneous_interval"])
    for r in h:
        if r["arm"]=="full":
            print(r["author"],r["trial"],[(w,round(min(v["log_ratios"]),3) if "log_ratios" in v else v["reason"],
                  v.get("log_ratios",[]).index(min(v["log_ratios"])) if "log_ratios" in v else None) for w,v in r["views"].items()])


if __name__=="__main__":main()
