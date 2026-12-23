"""Recompute fit selection, four-panel scoring and edge observations without producer helpers."""
from itertools import combinations
import gzip
import json
from math import isclose
from pathlib import Path
from statistics import mean

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"results/E2359/calibration_v1"
DOMAINS={"full":[range(13,16),range(16,19),range(19,22),range(22,28)],
         "reduced":[range(13,16),range(16,19),[26,27]]}


def read(p):
    return json.loads(p.read_bytes())


def difference(k,x,y):
    if x is None or y is None:
        return None
    if k==13:
        return sum(abs(x[str(i)]-y[str(i)]) for i in range(1,7))/6
    if isinstance(x,dict):
        return .5*sum(abs(x.get(i,0)-y.get(i,0)) for i in sorted(set(x).union(y)))
    return abs(x-y)


def reference_audit(w,settings):
    roster=set(read(BASE/"freeze.json")["roster"])
    refs={f:[read(BASE/"reference"/(f+"_"+str(i))/(w+".json")) for i in range(4)] for f in roster}
    for name,value in settings.items():
        current=roster if name=="all" else roster-{name.removeprefix("without_")}
        manual={}
        for k in range(1,28):
            v=[difference(k,a["statistics"][str(k)],b["statistics"][str(k)]) for f in current
               for a,b in combinations(refs[f],2)]
            if None not in v:
                manual[str(k)]=max(1e-8,mean(v))
        if set(manual)!=set(value["scale"]) or any(not isclose(v,value["scale"][k],abs_tol=1e-13)
                                                   for k,v in manual.items()):
            raise ValueError("Reference normalization")
    return refs


def verify(target,refs,config,values,domains):
    checks=0
    for family,entry in values.items():
        if entry is None:
            continue
        ref=refs[family]
        scale=config["scale"]
        fitted=[]
        for j,obj in enumerate(ref):
            ds=[difference(k,target["statistics"][str(k)],obj["statistics"][str(k)]) for k in range(1,13)]
            if None not in ds:
                fitted.append((sum(x/scale[str(k)] for k,x in enumerate(ds,1)),j))
        if min(fitted)[1]!=entry["reference"]:
            raise ValueError("Reference selection")
        selected=ref[entry["reference"]]
        for i,(a,b) in enumerate(zip([target["statistics"],*target["omissions"]],
                                     [selected["statistics"],*selected["omissions"]],strict=True)):
            vals=[]
            for domain in domains:
                ds=[difference(k,a[str(k)],b[str(k)]) for k in domain]
                vals.append(mean(d/scale[str(k)] for d,k in zip(ds,domain,strict=True)))
                if i==0 and any(not isclose(d,entry["discrepancies"][str(k)],abs_tol=1e-12)
                                for d,k in zip(ds,domain,strict=True)):
                    raise ValueError("Individual discrepancy")
            if not isclose(mean(vals),entry["scores"][i],abs_tol=1e-12):
                raise ValueError("Domain or omission score")
            checks+=1
    return checks


def edges(book,w,report,layout):
    sums=[0.,0.]
    lines=words=0
    for r in layout:
        if r["witness"]!=w:
            continue
        lengths=[len(word) for word in book[r["page"],r["ordinal"]]]
        if len(lengths)<3:
            continue
        interior=sum(lengths[1:-1])/(len(lengths)-2)
        sums[0]+=lengths[0]-interior
        sums[1]+=lengths[-1]-interior
        lines+=1
        words+=len(lengths)
    if lines!=report["lines"] or words!=report["core_support"]["words"]:
        raise ValueError("Mask coverage")
    if not all(isclose(v/lines,report["statistics"][str(26+i)],abs_tol=1e-11) for i,v in enumerate(sums)):
        raise ValueError("Signed edge contrast")
    return lines


def main():
    settings=read(BASE/"thresholds.json")
    layout=[json.loads(s) for s in (ROOT/"results/E2359/calibration_design/layout.jsonl").read_bytes().splitlines()]
    report={}
    for w in ("IT","ZL"):
        refs=reference_audit(w,settings[w])
        path=BASE/("assignments_"+w+".json.gz")
        released=json.loads(gzip.decompress(path.read_bytes()))
        checks=lines=0
        for ident,rows in released.items():
            folder=BASE/"challenge"/ident
            target=read(folder/(w+".json"))
            book={(p,i):words for p,i,words in json.loads(gzip.decompress((folder/"known_book.json.gz").read_bytes()))}
            lines+=edges(book,w,target,layout)
            for key,config in settings[w].items():
                for panel,domains in DOMAINS.items():
                    checks+=verify(target,refs,config,rows[key][panel]["values"],domains)
        report[w]=dict(books=len(released),eligible_lines_checked=lines,domain_weighted_scores_checked=checks)
    (BASE/"distance_audit.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())
    print(report)


if __name__=="__main__":
    main()
