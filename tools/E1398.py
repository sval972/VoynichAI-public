"""Count length returns in exact directed transition classes."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import permutations
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1397 as previous, E1255 as paths

base, archive = previous.base, previous.archive
REPRESENTATIONS = previous.REPRESENTATIONS
OUT = "results/E1398"
REG = "data/metadata/E1398_registration.json"
CLOSURE = "data/metadata/E1397_exposure_and_closure.json"


def sources():
    seal = base.load(CLOSURE)
    assert seal["closed"] and seal["auditor"]["status"]=="AUDIT_PASS"
    return {phase:seal[phase]["outputs"] for phase in ("producer","auditor")}


def returns(sequence,audit):
    if audit:
        return sum(sequence[i-1]==sequence[i+1]!=sequence[i] for i in range(1,len(sequence)-1))
    return sum(a==c and a!=b for a,b,c in zip(sequence,sequence[1:],sequence[2:]))


def typeclass(sequence,audit):
    key = paths.signature(sequence)
    assert paths.ORDER_CAP==4096
    bounds,variants = paths.spellings(key,audit)
    if variants:
        assert tuple(sequence) in variants and len(variants)<=min(bounds)
    else:
        assert max(bounds)>4096
    hist = Counter(returns(s,audit) for s in variants)
    return bounds,hist


def prepare(original,audit,budget):
    records,varying = [],[]
    reasons = Counter()
    for row in original["lines"]:
        budget()
        r = {k:row[k] for k in ("source_index","locus","group","page","fold")}
        if "unsupported" in row:
            r.update(status="UNSUPPORTED_UNIT",unsupported=row["unsupported"])
        else:
            sequence = row["lengths"][2:-1]
            assert sum(row["half_sizes"])==len(sequence)
            if len(sequence)<3:
                r.update(status="SHORT_INTERIOR",interior_size=len(sequence))
            else:
                bounds,hist = typeclass(sequence,audit)
                status = "VARIABLE" if len(hist)>1 else "CONSTANT" if hist else "OVER_CAP"
                r.update(status=status,bounds=bounds,triple_slots=len(sequence)-2,
                         variants=sum(hist.values()),histogram={str(k):n for k,n in sorted(hist.items())})
                if status=="VARIABLE":
                    varying.append((r,sequence,hist))
        reasons[r["status"]] += 1
        records.append(r)
    assert len(records)==original["support"]["lines"] and len({r["source_index"] for r in records})==len(records)
    assert len(records)-reasons["UNSUPPORTED_UNIT"]==original["support"]["eligible"]
    groups = len({r["group"] for r,_,_ in varying})
    slots = sum(r["triple_slots"] for r,_,_ in varying)
    support = dict(lines=len(records),varying=len(varying),groups=groups,triples=slots,reasons=dict(reasons),
                   passes=len(varying)>=24 and groups>=10 and slots>=100)
    return dict(support=support,records=records),varying


def score(prepared,audit,seed):
    record,varying = prepared
    groups = defaultdict(lambda:[0,0,F()])
    for row,seq,hist in varying:
        actual = returns(seq,audit)
        assert hist[actual]>0
        expected = F(sum(k*n for k,n in hist.items()),sum(hist.values()))
        row.update(actual=actual,expected=str(expected))
        result = groups[row["group"]]
        result[0] += row["triple_slots"]
        result[1] += actual
        result[2] += expected
    assert sum(t[0] for t in groups.values())==record["support"]["triples"]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summary = sampler([dict(group=g,glyphs=n,gain_bits=float(1000*(a-e))) for g,(n,a,e) in sorted(groups.items())],seed)["summary"]
    return record | dict(summary=summary,group_totals={g:[n,a,str(e)] for g,(n,a,e) in groups.items()},
                         observed=sum(a for _,a,_ in groups.values()),
                         expected=str(sum((e for _,_,e in groups.values()),F())))


def decision(values):
    if all(s["mean"]>5 and s["low"]>0 for s in values):
        return "RETURN_EXCESS"
    if all(s["mean"]<-5 and s["high"]<0 for s in values):
        return "RETURN_DEFICIT"
    if all(s["low"]>=-5 and s["high"]<=5 for s in values):
        return "SMALL_RESIDUAL"
    return "UNRESOLVED"


def evaluate(original,audit,budget):
    assert original["decisions"]==dict(literal="SMALL_RESIDUAL",grouped="SMALL_RESIDUAL")
    views = {v:{} for v in base.VIEWS}
    decisions = {}
    for j,rep in enumerate(REPRESENTATIONS):
        results = {v:prepare(original["views"][v][rep],audit,budget) for v in base.VIEWS}
        if not all(r[0]["support"]["passes"] for r in results.values()):
            decisions[rep] = "UNASSESSABLE_SUPPORT"
            for v,r in results.items():
                views[v][rep] = r[0]
            continue
        for i,(v,r) in enumerate(results.items()):
            views[v][rep] = score(r,audit,1398000+2*j+i)
        decisions[rep] = decision([r[rep]["summary"] for r in views.values()])
    return dict(outcome=decisions["literal"],decisions=decisions,views=views)


def selfcheck(audit):
    examples = ((2,4,6),(2,4,2,2,4,6),(2,4,2,5,2,4,2))
    for seq in examples:
        key = paths.signature(seq)
        compatible = {s for s in permutations(seq) if paths.signature(s)==key}
        _,hist = typeclass(seq,audit)
        assert hist==Counter(returns(s,not audit) for s in compatible)
    assert typeclass(examples[0],audit)[1]=={0:1}
    # Exact repeated transition classes can vary the number of returns.
    assert any(len(typeclass(seq,audit)[1])>1 for seq in examples)
    large = (1,)+tuple(x for a in range(2,11) for x in (a,1))
    assert typeclass(large,audit)[1]=={}


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed==sources()[phase] and all(base.sha(p)==h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: exact length paths, repeated transitions and bound fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start,consumed = time.monotonic(),[]
    cap = 4*1024**2

    def budget():
        assert time.monotonic()-start<90

    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            path,digest = next(iter(allowed.items()))
            journal.write(json.dumps(dict(path=path,digest=digest))+"\n")
            journal.flush()
            consumed.append(path)
            result = evaluate(json.loads(archive.read_once(path,digest,cap=cap)),audit,budget)
        budget()
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"word-length return classes")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<cap
        base.write(output,result,True)
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],decisions=result["decisions"],
                       views={v:{rep:{k:d[k] for k in ("support","summary","observed","expected") if k in d}
                                 for rep,d in reps.items()} for v,reps in result["views"].items()},
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
