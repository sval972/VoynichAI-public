"""Measure donor-coverage sensitivity in paired forms of known writing."""

from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from tools import E1960 as historical
from tools import E1965 as nested

history,half=historical.history,historical.half
base,page,encode,pairing=historical.base,historical.page,historical.encode,historical.pairing
SOURCE,FORMS=historical.SOURCE,historical.FORMS
capacity=nested.capacity
OUT="results/E1966"
REG="data/metadata/E1966_registration.json"
PROTOCOL="experiments/E1966_HISTORICAL_DONOR_THINNING_PROTOCOL.md"
CODE="tools/E1966.py"
CONDITIONS=("THIN","FULL")


def kept_loci(name,side,loci):
    ranked=sorted(loci,key=lambda line:(sha256(encode([1966000,name,side,line])).digest(),line))
    return frozenset(ranked[:max(2,(len(ranked)+1)//2)])


def slots(records,form):
    out=[]
    for i,r in records:
        w=r["words"][form]
        a,b=historical.half.half.split(w)
        assert a and b
        out.append(half.Slot(r["locus"],i,a,b,(len(w),1,a[-1:]+b[:1])))
    return out


def page_tests(name,rows,fits,audit):
    by_side=[[r for s,r in rows if s==j] for j in (0,1)]
    loci=[{r["locus"] for r in k} for k in by_side]
    assert not loci[0]&loci[1]
    shape=[len(x) for x in loci]
    receipt=dict(lines=shape,paired_positions=len(rows),eligible=min(shape)>=2)
    if not receipt["eligible"]:
        return receipt
    paired=[]
    for k,fit in enumerate(fits):
        paired.append(fit.familiar)
    parts=[]
    for i,records in enumerate(by_side):
        donor_lines=loci[1-i]
        thin=kept_loci(name,1-i,donor_lines)
        target=[(j,r) for j,r in enumerate(records) if all(w in known for w,known in zip(r["words"],paired,strict=True))]
        donors=[(j,r) for j,r in enumerate(by_side[1-i]) if all(w in known for w,known in zip(r["words"],paired,strict=True))]
        out=dict(paired_selected=len(records),paired_known=len(target),
                 changed_known=sum(r["words"][0]!=r["words"][1] for _,r in target),
                 id_sha256=sha256(encode([r["id"] for _,r in target])).hexdigest(),
                 donor_id_sha256=sha256(encode([r["id"] for _,r in donors])).hexdigest(),
                 full_donor_lines=len(donor_lines),thin_donor_lines=len(thin),
                 thin_loci_sha256=sha256(encode(sorted(thin))).hexdigest(),forms={})
        for fi,f in enumerate(FORMS):
            targets=slots(target,fi)
            whole_donor=slots(donors,fi)
            den,repeats,ops=capacity.previous.cross_counts(targets,audit)
            tests,converted=nested.nested_part(targets,whole_donor,thin,fits[fi],den,ops)
            active_widths={len(w) for w in converted}
            support=sum(n for (a,b),n in ops.items() if a[0] in active_widths)
            out["forms"][f]=dict(tests={new:tests[old] for new,old in zip(CONDITIONS,nested.CONDITIONS,strict=True)},
                                 den=den,exact_repeats=repeats,support=support)
        assert len({m["den"] for m in out["forms"].values()})==1
        parts.append(out)
    return receipt | dict(parts=parts)


def compare(ledger,audit):
    out={}
    paired={}
    for fi,form in enumerate(FORMS):
        rates={s:{} for s in (*CONDITIONS,"SHORTFALL_DROP","OBSERVED_DROP","CEILING_DROP")}
        for name,r in ledger.items():
            parts=[p["forms"][form] for p in r.get("parts",())]
            den=sum(p["den"] for p in parts)
            if not den:
                continue
            moments={}
            for s in CONDITIONS:
                states=[p["tests"][s] for p in parts]
                obs=sum(p["absent_repeats"] for p in states)
                cap=fsum(p["ceiling"] for p in states)
                rates[s][name]=1000*(obs-cap)/den
                moments[s]=obs,cap
            a,b=moments["THIN"],moments["FULL"]
            rates["SHORTFALL_DROP"][name]=rates["THIN"][name]-rates["FULL"][name]
            rates["OBSERVED_DROP"][name]=1000*(a[0]-b[0])/den
            rates["CEILING_DROP"][name]=1000*(a[1]-b[1])/den
        paired[form]=rates["SHORTFALL_DROP"]
        out[form]={s:pairing.interval(v,1966000+30*fi+j,audit,1.000001) for j,(s,v) in enumerate(rates.items())}
    a,b=[paired[f] for f in FORMS]
    assert a.keys()==b.keys()
    return out,pairing.interval({p:a[p]-b[p] for p in a},1966070,audit,1.000001)


def evaluate(raw,audit,budget,checkpoint,owned):
    rows,lineage=history.paired_history(raw,audit,budget,owned)
    pages,index,folds=historical.source_frame(rows,budget)
    ledger={}
    for f in sorted(set(folds.values())):
        records=[(i,r) for i,r in enumerate(rows) if r["fold"]!=f]
        fits=[capacity.CapFit(slots(records,j),audit) for j in range(len(FORMS))]
        for page_name,recs in sorted(pages.items()):
            if folds[page_name]!=f:
                continue
            info=page_tests(page_name,recs,fits,audit)
            ledger[page_name]=info
            checkpoint(dict(stage="PAIRED_THIN_DONOR_PAGE",page=page_name,positions=info["paired_positions"]))
            budget()
    support={}
    for form in FORMS:
        help_pairs={p:sum(x["forms"][form]["support"] for x in q.get("parts",())) for p,q in ledger.items()}
        n=sum(help_pairs.values())
        ng=sum(x>0 for x in help_pairs.values())
        support[form]=dict(pairs=n,pages=ng,passes=n>=200 and ng>=25)
    prefix="HISTORICAL_DONOR_THINNING_"
    result=dict(lineage=lineage,ledger=ledger,support=support)
    if not all(s["passes"] for s in support.values()):
        return result | dict(outcome=prefix+"UNASSESSABLE")
    effect,delta=compare(ledger,audit)
    decisions=list(effect.values())
    positive=all(x["SHORTFALL_DROP"]["positive"] for x in decisions)
    threshold=all(x["THIN"]["positive"] and not x["FULL"]["positive"] for x in decisions)
    verdict=("DECISION_CHANGE" if positive and threshold else "SHARED_SHIFT" if positive else
             "EQUIVALENT" if all(x["SHORTFALL_DROP"]["equivalent"] for x in decisions) else "OPEN")
    return result | dict(outcome=prefix+verdict,comparison=effect,abbreviated_minus_expanded=delta)


def qualify():
    historical.qualify()
    nested.qualify()
    source={"line"+str(i) for i in range(7)}
    assert len(kept_loci("page",0,source))==4
    assert kept_loci("page",0,source)==kept_loci("page",0,set(reversed(sorted(source))))
    assert kept_loci("page",1,{"a","b"})=={"a","b"}


def fixture():
    n=0
    words=("aabaaa","babaab")
    for j in range(65):
        name="owned-donor-page-"+str(j)
        kept=[kept_loci(name,s,{name+".row"+str(i) for i in range(12) if i%2==s}) for s in (0,1)]
        for line in range(12):
            s=line%2
            retained=name+".row"+str(line) in kept[s]
            for k in range(25):
                w=words[1-s] if not retained and k%7==3 else words[s]
                yield historical.previous.rec(n,name,line,w,w[-1]+"e")
                n+=1


def run_once(path,digest,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                budget()
            base.write(f"{out}/{phase}_source_journal.json",dict(path=path,sha256=digest,
                       role="DERIVED_E013_PAIRED_HISTORICAL"))
            consumed.append(path)
            raw=history.historical.historical.read(path,digest)
            result=evaluate(raw,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",
            dict(freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
                 remaining_passes_retired=True,elapsed=time.monotonic()-start))
        raise


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        p=out+"/invented_historical.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for r in fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt=run_once(p,base.sha(p),out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert result['outcome']=='HISTORICAL_DONOR_THINNING_DECISION_CHANGE'
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["paired marker projection and line-only mask","exact nested absence capacities",
                "planted coverage-sensitive decision","both complete invented paths"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys()&reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS")
        return
    print(json.dumps(run_once(*next(iter(SOURCE.items())),OUT,"--audit" in sys.argv,freeze)))


if __name__=="__main__":
    main()
