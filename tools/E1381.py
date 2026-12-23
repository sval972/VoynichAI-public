"""Compare matched one-substitution concentration in Voynich and known writing."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
import io
import json
from math import comb
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1350 as prior, E1368 as related

base,archive = prior.base,prior.archive
VIEWS = prior.VIEWS
OUT = "results/E1381"
REG = "data/metadata/E1381_registration.json"
OLD_REG = prior.REG
CLOSURE = "data/metadata/E1350_exposure_and_closure.json"


def sources():
    c = base.load(CLOSURE)
    assert c["status"]=="COMPLETE_AUDITED_EXACT_SCOPE_CLOSED" and c["protected_source_passes"]==0
    r = base.load(OLD_REG)["sources"]
    assert set(r)=={*prior.role.FRAME.values(),prior.ALIGNMENT,prior.RUNS}
    assert all(r[p]==prior.frames.SOURCES[p] for p in prior.role.FRAME.values())
    assert all(r[p]==h for p,h in prior.historical.SOURCES.items())
    return r


def select(rows,audit,budget):
    pools = defaultdict(Counter)
    for r in rows:
        for w in r["words"]:
            pools[r["group"],len(w)][w] += 1
    probabilities = {}
    for k,c in pools.items():
        denom = comb(c.total(),2)
        if denom:
            probabilities[k] = F(related.substitutes(c,audit),denom)
    cells = defaultdict(list)
    all_pairs = 0
    for r in rows:
        words = r["words"]
        all_pairs += comb(len(words),2)
        size = (len(words)>=4)+(len(words)>=7)
        lengths = defaultdict(Counter)
        for w in words:
            lengths[len(w)][w] += 1
        for n,c in lengths.items():
            trials = comb(c.total(),2)
            if not trials:
                continue
            p = probabilities[r["group"],n]
            seen = related.substitutes(c,audit)
            assert 0<=seen<=trials
            key = n,size,sum(p>=e for e in prior.EDGES)
            cells[key].append((r["group"],trials,seen,p))
        budget()
    return cells,all_pairs


def decision(s):
    if not s:
        return "UNASSESSABLE_SUPPORT"
    def positive(x):
        return x["mean"]>.005 and x["low"]>0
    if not all(positive(s[v]) for v in prior.reuse.VIEWS):
        return "NATIVE_SUBSTITUTION_GATE_MISSED"
    if all(positive(s[v]) for v in prior.historical.FORMS):
        return "SHARED_WITH_KNOWN_WRITING"
    if all(s[v]["low"]>=-.005 and s[v]["high"]<=.005 for v in prior.historical.FORMS):
        return "HISTORICAL_WITHIN_ZERO"
    return "UNRESOLVED"


def run(read,audit,budget):
    split = base.load(prior.original.scope.SPLIT)
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    observations = {v:json.loads(read(prior.role.FRAME[v])) for v in prior.reuse.VIEWS}
    for v,lines in observations.items():
        info = prior.frames.validate_frame(lines,split,folds,base.ALPHABET)
        assert (info["lines"],info["groups"])==prior.role.EXPECTED[v][:2]
    pairs,matching = prior.cross.match(*(observations[v] for v in prior.reuse.VIEWS),audit)
    assert (len(pairs),matching["support"]["groups"])==(679,43)
    hrows,history = prior.historical.paired_runs(io.BytesIO(read(prior.ALIGNMENT)),io.BytesIO(read(prior.RUNS)),
                                               audit,budget,True)
    selected = [r for r in hrows if all(len(w)<=65 for v in prior.historical.FORMS for w in r["forms"][v])]
    rows = {v:[dict(group=p[i]["group"],words=p[i]["line"].split(" ")[1:]) for p in pairs]
            for i,v in enumerate(prior.reuse.VIEWS)}
    rows.update({v:[dict(group=r["group"],words=r["forms"][v][1:]) for r in selected]
                 for v in prior.historical.FORMS})
    cells,counts = {},{}
    for v,records in rows.items():
        cells[v],counts[v] = select(records,audit,budget)
    keys,support = prior.support(cells,counts)
    for r in support.values():
        r["observed_substitution"] = r.pop("observed_equal")
    summaries,groups,contrast = {},{},None
    if all(r["passes"] for r in support.values()):
        groups = {v:prior.aggregate(c,keys) for v,c in cells.items()}
        forms = (prior.reuse.VIEWS,prior.historical.FORMS)
        native,known = [prior.previous.paired({v:groups[v] for v in fs},1381000+i,audit)
                        for i,fs in enumerate(forms)]
        summaries = native["summaries"] | known["summaries"]
        ds = [(a+b-c-d)/2 for a,b,c,d in zip(*[r["draws"][v] for r,fs in zip((native,known),forms)
                                                for v in fs],strict=True)]
        q = prior.original.train.prior.oracle.quantile if audit else prior.previous.np.quantile
        a,b,c,d = [summaries[v]["mean"] for v in VIEWS]
        contrast = dict(mean=(a+b-c-d)/2,low=float(q(ds,.025)),high=float(q(ds,.975)),draws=ds)
    return dict(outcome=decision(summaries),support=support,summaries=summaries,
                groups=groups,contrast=contrast,
                cells=[dict(length=k[0],size=k[1],pool_probability_bin=k[2],
                            counts={v:prior.total(c[k]) for v,c in cells.items()}) for k in keys],
                history=dict(statuses=history["statuses"],original_pages=history["original_pages"],
                             original_runs=len(hrows),admitted_runs=len(selected)))


def selfcheck(audit):
    words = ["at","at","ab","bat","bad","car"]
    count = Counter(w for w in words if len(w)==2)
    brute = sum(sum(x!=y for x,y in zip(a,b))==1 for a,b in combinations(count.elements(),2))
    assert brute==2==related.substitutes(count,audit)
    cells,pairs = select([dict(group="g",words=words)],audit,lambda:None)
    assert pairs==15
    assert sorted((x[1],x[2],x[3]) for rows in cells.values() for x in rows)==[(3,1,F(1,3)),(3,2,F(2,3))]


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed==sources() and len(allowed)==4
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    if preflight:
        print(f"{phase}: exact known-writing archive scope and weighted substitution fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start = time.monotonic()
    consumed = []
    def budget():
        assert time.monotonic()-start<90
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(p):
                budget()
                assert p in allowed and p not in consumed
                journal.write(json.dumps(dict(path=p,digest=allowed[p]))+"\n")
                journal.flush()
                consumed.append(p)
                return archive.read_once(p,allowed[p],cap=192*1024**2)
            result = run(read,audit,budget)
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"historical substitution concentration")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<8*1024**2
        base.write(output,result,True)
        budget()
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       support=result["support"],summaries=result["summaries"],common_cells=len(result["cells"]),
                       contrast={k:x for k,x in (result["contrast"] or {}).items() if k!="draws"},
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
