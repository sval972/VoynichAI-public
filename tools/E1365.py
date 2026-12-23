"""Test additional marked-break glyph shortening conditional on word count."""
from collections import defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1358 as length, E1364 as end

base = length.base
OUT = "results/E1365"
REG = "data/metadata/E1365_registration.json"
CLOSURES = ["data/metadata/E1364_exposure_and_closure.json",
            "data/metadata/E1358_exposure_and_closure.json"]
TYPES = ("MARKED","GAP")
METRICS = ("observed","predicted","residual")
CAP = 16*1024**2


def sources():
    closures = [base.load(p) for p in CLOSURES]
    assert all(c["auditor"]["status"]=="AUDIT_PASS" for c in closures)
    return {phase:{p:h for c in closures for p,h in c[phase]["outputs"].items()}
            for phase in ("producer","auditor")}


def expectations(rows,queries,audit):
    bins = defaultdict(lambda:defaultdict(list))
    for r in rows:
        bins[r["K"]][r["group"]].append(r["N"])
    output = {}
    for k,g in sorted(queries):
        data = bins[k]
        groups = len(data)-int(g in data)
        if audit:
            rest = [n for name,lengths in data.items() if name!=g for n in lengths]
            n,total = len(rest),sum(rest)
        else:
            removed = data.get(g,[])
            n = sum(map(len,data.values()))-len(removed)
            total = sum(map(sum,data.values()))-sum(removed)
        value = Fraction(total,n) if n>=5 and groups>=3 else None
        output[k,g] = (n,groups,value)
    return output


def prepare(ledger,projected,old,audit):
    rows = projected["rows"]
    by_id = {r["source_index"]:r for r in rows}
    assert len(by_id)==len(rows)==sum(r["run_size"] for r in ledger)
    pointers = [j for item in ledger for j in item["source_indices"]]
    assert len(set(pointers))==len(pointers) and all(3<=r["K"]<=r["N"] for r in rows)
    original = defaultdict(lambda:defaultdict(list))
    for item in ledger:
        found = [by_id[j] for j in item["source_indices"]]
        assert all(r["group"]==item["group"] for r in found)
        if item["run_size"]>1:
            assert [r["N"] for r in found]==item["lengths"] and len(found)==2
            if item["category"] in TYPES:
                original[item["group"]][item["category"]].append(dict(item,K=[r["K"] for r in found]))
    common = {g:slots for g,slots in original.items() if all(slots[t] for t in TYPES)}
    original_counts = {t:sum(len(slots[t]) for slots in common.values()) for t in TYPES}
    assert len(common)==old["common_groups"]
    assert [original_counts[t] for t in TYPES]==[old["matched_marked"],old["matched_gap"]]
    queries = {(k,g) for g,slots in common.items() for items in slots.values() for item in items for k in item["K"]}
    refs = expectations(rows,queries,audit)
    admitted = {}
    for g,slots in sorted(common.items()):
        kept = {t:[] for t in TYPES}
        for t in TYPES:
            for item in slots[t]:
                cells = [refs[k,g] for k in item["K"]]
                item["support"] = [list(c[:2]) for c in cells]
                item["forecast"] = [None if c[2] is None else str(c[2]) for c in cells]
                if all(c[2] is not None for c in cells):
                    kept[t].append(item)
        if all(kept.values()):
            admitted[g] = kept
    supported_counts = {t:sum(len(slots[t]) for slots in admitted.values()) for t in TYPES}
    support = dict(original_groups=len(common),groups=len(admitted),original=original_counts,supported=supported_counts)
    support["passes"] = len(admitted)>=6 and all(
        supported_counts[t]>=10 and 5*supported_counts[t]>=4*original_counts[t] for t in TYPES)
    return dict(support=support,ledger=common),admitted


def score(admitted,audit,seed):
    groups = {}
    for g,slots in admitted.items():
        means = {}
        for t,items in slots.items():
            observed = Fraction(sum(r["lengths"][0]-r["lengths"][1] for r in items),len(items))
            predicted = sum((Fraction(r["forecast"][0])-Fraction(r["forecast"][1]) for r in items),Fraction())/len(items)
            means[t] = dict(observed=observed,predicted=predicted,residual=observed-predicted)
        values = {k:means["MARKED"][k]-means["GAP"][k] for k in METRICS}
        assert values["observed"]==values["predicted"]+values["residual"]
        groups[g] = values
    sampler = base.reference_bootstrap if audit else base.bootstrap
    return {k:sampler([dict(group=g,glyphs=1,gain_bits=float(r[k]))
                       for g,r in groups.items()],seed)["summary"] for k in METRICS}


def evaluate(endpoints,counts,audit):
    views,admitted = {},{}
    for v in length.VIEWS:
        views[v],admitted[v] = prepare(endpoints["ledger"][v],counts["views"][v],endpoints["support"][v],audit)
    result = dict(outcome="UNASSESSABLE_SUPPORT",views=views,summaries={})
    if not all(r["support"]["passes"] for r in views.values()):
        return result
    summaries = {v:score(admitted[v],audit,1365000+i) for i,v in enumerate(length.VIEWS)}
    vals = [s["residual"] for s in summaries.values()]
    outcome = "UNRESOLVED"
    if all(r["mean"]>2 and r["low"]>0 for r in vals):
        outcome = "REMAINING_SHORTENING"
    elif all(r["mean"]<-2 and r["high"]<0 for r in vals):
        outcome = "REVERSE_RESIDUAL"
    elif all(r["low"]>=-2 and r["high"]<=2 for r in vals):
        outcome = "SMALL_RESIDUAL"
    result.update(outcome=outcome,summaries=summaries)
    return result


def selfcheck(audit):
    rows = [dict(group=g,K=3,N=n) for g,n in
            [("a",30),("a",45),("b",3),("b",6),("c",9),("c",12),("d",15)]]
    refs = expectations(rows,{(3,"a"),(3,"c"),(4,"a")},audit)
    assert refs[3,"a"]==(5,3,Fraction(9))
    assert refs[3,"c"]==(5,3,Fraction(99,5))
    assert refs[4,"a"]==(0,0,None)
    assert expectations(rows[:-1],{(3,"a")},audit)[3,"a"]==(4,2,None)
    admitted = {"a":{"MARKED":[dict(lengths=[20,12],forecast=["20","12"])],
                     "GAP":[dict(lengths=[20,18],forecast=["20","18"])]}}
    assert score(admitted,audit,1)["residual"]["mean"]==0
    admitted["a"]["MARKED"][0]["lengths"] = [20,10]
    assert score(admitted,audit,1)["residual"]["mean"]==2


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    assert reg["sources"]==sources()
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    allowed = reg["sources"][phase]
    assert len(allowed)==2
    if preflight:
        print(f"{phase}: group exclusion, thin cells and residual fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start = time.monotonic()
    consumed = []
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(p):
                assert p in allowed and p not in consumed and time.monotonic()-start<60
                journal.write(json.dumps(dict(path=p,digest=allowed[p]))+"\n")
                journal.flush()
                consumed.append(p)
                with (ROOT/p).open("rb") as handle:
                    blob = handle.read(CAP+1)
                assert len(blob)<=CAP and sha256(blob).hexdigest()==allowed[p]
                with gzip.GzipFile(fileobj=BytesIO(blob)) as handle:
                    decoded = handle.read(CAP+1)
                assert len(decoded)<=CAP
                return json.loads(decoded)
            result = evaluate(read(f"{end.OUT}/{phase}.json.gz"),read(f"{length.OUT}/{phase}.json.gz"),audit)
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"marked shortening at fixed counts")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<4*1024**2
        base.write(output,result,True)
        assert time.monotonic()-start<60
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       summaries=result["summaries"],support={v:r["support"] for v,r in result["views"].items()},
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
