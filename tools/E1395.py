"""Test line-specific ordered fragment sharing at fixed complete spellings."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1394 as previous

base, archive = previous.base, previous.archive
OUT = "results/E1395"
REG = "data/metadata/E1395_registration.json"
CLOSURE = "data/metadata/E1394_exposure_and_closure.json"
METRICS = ("unequal","equal","total","lag1","lag2")


def sources():
    seal = base.load(CLOSURE)
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {phase:base.SOURCES | seal[phase]["outputs"] for phase in ("producer","auditor")}


def prepare(frame,original,audit):
    cells = defaultdict(list)
    reasons = Counter()
    for row,prior in zip(frame,original["lines"],strict=True):
        assert all(row[k]==prior[k] for k in ("source_index","locus","group","page","fold"))
        words = row["line"].split(" ")
        assert len(words)==prior["words"]
        for (i,remote,near,target),entry in zip(previous.triples(words,audit),prior["targets"],strict=True):
            lengths = [len(remote),len(near),len(target)]
            assert i==entry["index"] and lengths==entry["lengths"]
            status = "SHORT_CORE" if min(lengths)<2 else "DONOR_LENGTH_MISMATCH" if len(remote)!=len(near) else "MATCHED"
            assert status==entry["status"]
            reasons[status] += 1
            if status=="MATCHED":
                key = (row["group"],len(near),len(target),i==3,i==len(words)-1)
                cells[key].append((row["source_index"],i,near,remote,target,[entry[k][0] for k in ("lag1","lag2")]))
    assert dict(reasons)==original["support"]["reasons"]
    assert sum(len(rows)*(key[1]-1)*(key[2]-1) for key,rows in cells.items())==original["support"]["opportunities"]
    ledgers, support = {},Counter()
    groups = set()
    for key,rows in sorted(cells.items()):
        same_line = Counter(r[0] for r in rows)
        swaps = (len(rows)**2-sum(n*n for n in same_line.values()))//2
        group,m,n,second,last = key
        slots = (m-1)*(n-1)
        ledger = dict(group=group,lengths=[m,n],remote_second=second,target_last=last,swaps=swaps,
                      targets=[[r[0],r[1]] for r in rows],opportunities_per_target=slots)
        ledgers[key] = ledger
        if swaps:
            support["targets"] += len(rows)
            support["swaps"] += swaps
            support["opportunities"] += len(rows)*slots
            groups.add(group)
    info = dict(targets=support["targets"],swaps=support["swaps"],opportunities=support["opportunities"],groups=len(groups),
                all_targets=reasons["MATCHED"],cells=len(cells),unsupported_cells=sum(not r["swaps"] for r in ledgers.values()))
    info["passes"] = info["targets"]>=120 and info["groups"]>=12 and info["opportunities"]>=1000 and info["swaps"]>=100
    return dict(support=info,cells=list(ledgers.values())),cells,ledgers


@lru_cache(maxsize=8192)
def bigrams(core):
    return Counter(zip(core,core[1:]))


def count(donor,target,audit):
    if audit:
        return previous.direct_count(donor,target)
    a,b = bigrams(donor),bigrams(target)
    return sum(n*b[k] for k,n in a.items())


def parts(row,target,audit):
    near,remote = row[2:4]
    first,second = count(near,target,audit),count(remote,target,audit)
    equal = (first if near==target else 0)+(second if remote==target else 0)
    return first+second-equal,equal,first,second


def cell_counts(rows,swaps,audit):
    actual = [parts(r,r[4],audit) for r in rows]
    assert all(list(c[2:])==r[5] for c,r in zip(actual,rows,strict=True))
    totals = [0]*4
    crossed = [0]*4
    comparisons = 0
    candidates = product(range(len(rows)),repeat=2) if audit else combinations(range(len(rows)),2)
    for i,j in candidates:
        if rows[i][0]==rows[j][0]:
            continue
        pairs = ((i,j),) if audit else ((i,j),(j,i))
        for a,b in pairs:
            comparison = parts(rows[a],rows[b][4],audit)
            for k,(x,y) in enumerate(zip(actual[a],comparison,strict=True)):
                totals[k] += x
                crossed[k] += y
            comparisons += 1
    assert comparisons==2*swaps and sum(totals[:2])==sum(totals[2:]) and sum(crossed[:2])==sum(crossed[2:])
    return totals,crossed


def score(prepared,audit,seed):
    record,cells,ledgers = prepared
    groups = defaultdict(lambda:[0,*[F() for _ in METRICS]])
    for key,ledger in ledgers.items():
        swaps = ledger["swaps"]
        rows = cells[key]
        a,b = cell_counts(rows,swaps,audit)
        if not swaps:
            continue
        ledger.update(actual=a,crossed=b,ordered_assignments=2*swaps)
        unequal,equal,lag1,lag2 = (x-y for x,y in zip(a,b,strict=True))
        total = unequal+equal
        assert total==lag1+lag2
        group = groups[ledger["group"]]
        group[0] += len(rows)*ledger["opportunities_per_target"]
        for j,x in enumerate((unequal,equal,total,2*lag1,2*lag2),1):
            group[j] += F(x*len(rows),4*swaps)
    assert sum(r[0] for r in groups.values())==record["support"]["opportunities"]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {k:sampler([dict(group=g,glyphs=r[0],gain_bits=float(1000*r[j]))
                 for g,r in sorted(groups.items())],seed)["summary"] for j,k in enumerate(METRICS,1)}
    return record | dict(metrics=list(METRICS),groups={g:[r[0],*(str(x) for x in r[1:])] for g,r in groups.items()},summaries=summaries)


def evaluate(read,phase,audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    old = read(f"results/E1394/{phase}.json.gz")["views"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(f"results/E1165/v1/{v}/frame.json.gz")
        base.validate_frame(frame,split,folds,base.ALPHABET)
        prepared[v] = prepare(frame,old[v],audit)
    if not all(p[0]["support"]["passes"] for p in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views={v:p[0] for v,p in prepared.items()})
    views = {v:score(p,audit,1395000+i) for i,(v,p) in enumerate(prepared.items())}
    values = [d["summaries"]["unequal"] for d in views.values()]
    outcome = "UNRESOLVED"
    if all(s["mean"]>5 and s["low"]>0 for s in values):
        outcome = "UNEQUAL_CORE_EXCESS"
    elif all(s["mean"]<-5 and s["high"]<0 for s in values):
        outcome = "UNEQUAL_CORE_DEFICIT"
    elif all(s["low"]>=-5 and s["high"]<=5 for s in values):
        outcome = "SMALL_UNEQUAL_RESIDUAL"
    return dict(outcome=outcome,views=views)


def selfcheck(audit):
    equal = [(0,3,"ab","ab","ab",[1,1]),(1,3,"bc","bc","bc",[1,1])]
    assert cell_counts(equal,1,audit)==([0,4,2,2],[0,0,0,0])
    distinct = [(0,3,"ab","ab","abc",[1,1]),(0,4,"ab","ab","abc",[1,1]),(1,3,"bc","bc","bca",[1,1])]
    assert cell_counts(distinct,2,audit)==([8,0,4,4],[4,0,2,2])


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed==sources()[phase] and all(base.sha(p)==h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: spellings preserved, identical-core partition and same-line exclusions passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start,consumed = time.monotonic(),[]
    cap = 4*1024**2
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start<90
                journal.write(json.dumps(dict(path=path,digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path,allowed[path],cap=cap))

            result = evaluate(read,phase,audit)
        assert set(consumed)==set(allowed) and time.monotonic()-start<90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"between-line fragment reference")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<cap
        base.write(output,result,True)
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       views={v:{k:d[k] for k in ("support","summaries") if k in d} for v,d in result["views"].items()},
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
