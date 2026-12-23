"""Compare Currier-aware and pooled q-count dependence on matched TRAIN sides."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
import json
from math import fsum, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1416 as baseline, E1420 as geometry

base, archive, inputs = geometry.base, geometry.archive, geometry.inputs
OUT = "results/E1425"
REG = "data/metadata/E1425_registration.json"
CAP = geometry.CAP
METRICS = ("pooled_side", "aware_side", "attenuation", "aware_run")
IDENTITY = ("source_index", "locus", "page", "group", "fold")


def sources():
    seals = [base.load(f"data/metadata/E{n}_exposure_and_closure.json") for n in (1401,1420)]
    assert all(s.get("closed", s["passes_remaining"] == 0) and s["auditor"]["status"] == "AUDIT_PASS" for s in seals)
    return {p: inputs.sources() | seals[0][p]["outputs"] | seals[1][p]["outputs"]
            for p in ("producer", "auditor")}


def counts(events):
    totals, q_counts = Counter(), Counter()
    for r, _, cell, _, q in events:
        keys = (cell, (r["label"], cell))
        totals.update(keys)
        if q:
            q_counts.update(keys)
    return totals, q_counts


def fitting(events, audit):
    if not audit:
        return {f: counts(e for e in events if e[0]["fold"] != f) for f in range(5)}
    full = counts(events)
    tables = {}
    for f in range(5):
        held = counts(e for e in events if e[0]["fold"] == f)
        tables[f] = tuple(a-b for a,b in zip(full,held,strict=True))
    return tables


def marginal(table, cell, label, audit):
    totals, q = table
    fraction = Fraction if audit else lambda a,b: a/b
    b = fraction(2*q[cell]+1, 2*totals[cell]+2)
    key = (label, cell)
    return b, (q[key]+8*b)/(totals[key]+8)


def run_conditional(factors):
    independent = prod((a+b)/2 for a,b in factors)
    return [(independent+prod(p[i] for p in factors))/2 for i in (0,1)]


def side_comparison(runs, audit):
    independent = prod((a+b)/2 for a,b in runs)
    if audit:
        posterior = Fraction(1,2)
        side = Fraction(1)
        for a,b in reversed(runs):
            predicted = posterior*a+(1-posterior)*b
            side *= predicted
            posterior = posterior*a/predicted
    else:
        side = (prod(a for a,_ in runs)+prod(b for _,b in runs))/2
    return side, independent


def prepare(frame, geom, annotated, audit):
    data, events = baseline.prepare(frame)
    records = {r["source_index"]: r for r in data["records"]}
    geo = {r["source_index"]: r for r in geom["records"]}
    labels = {r["source_index"]: r for r in annotated["literal"]["records"]}
    assert records.keys() == geo.keys() == labels.keys()
    by_group = {}
    for sid,r in records.items():
        assert all(r[k] == geo[sid][k] == labels[sid][k] for k in IDENTITY)
        assert r.get("targets",[]) == geo[sid].get("targets",[])
        label = labels[sid]["label"]
        assert label in ("A","B",None) and by_group.setdefault(r["group"],label) == label
        r["label"] = label
    events = [e for e in events if e[0]["label"] is not None]
    table = fitting(events, audit)
    by_line = defaultdict(list)
    for r, i, cell, _, q in events:
        b, a = marginal(table[r["fold"]], cell, r["label"], audit)
        by_line[r["source_index"]].append((b,a,q))
    factors = {}
    for sid,r in records.items():
        if r["label"] is None:
            continue
        slots = by_line[sid]
        k = sum(q for _,_,q in slots)
        assert k == geo[sid]["q_count"] and len(slots) == geo[sid]["scored_slots"]
        factors[sid] = [geometry.likelihoods([x[j] for x in slots], k, audit) for j in (0,1)]
    sides, visited = defaultdict(list), set()
    original_links = 0
    for group, runs in geom["runs"].items():
        for run in runs:
            ids = run["lines"]
            page = records[ids[0]]["page"]
            for sid in ids:
                assert sid not in visited and (records[sid]["group"], records[sid]["page"]) == (group,page)
                visited.add(sid)
            original_links += len(ids)-1
            if by_group[group] is not None:
                pairs = [run_conditional([factors[i][j] for i in ids]) for j in (0,1)]
                sides[group,page].append((ids,pairs))
    assert visited == records.keys() and original_links == geom["support"]["links"]
    active_groups = set()
    n_sides = n_runs = 0
    eligible = {}
    for (g,page), runs in sorted(sides.items()):
        if not any(len(ids)>1 for ids,_ in runs):
            continue
        eligible[g,page] = runs
        n_runs += len(runs)-1
        active = [sum(abs(p[j][0]-p[j][1]) > max(p[j])*1e-12 for _,p in runs) for j in (0,1)]
        if min(active) >= 2:
            active_groups.add(g)
            n_sides += 1
    support = dict(lines=len(records), labeled_lines=len(factors), original_links=original_links,
                   targets=len(events), sides=len(eligible), informative_sides=n_sides,
                   informative_groups=len(active_groups), additional_runs=n_runs,
                   passes=n_sides >= 25 and len(active_groups) >= 15)
    return data | dict(support=support), eligible


def score(data, sides, audit, seed):
    groups = defaultdict(list)
    rows = []
    for (g,page), runs in sides.items():
        n = len(runs)-1
        b, b_run = side_comparison([p[0] for _,p in runs],audit)
        a, a_run = side_comparison([p[1] for _,p in runs],audit)
        pooled, aware, fit_gain = [inputs.log_ratio(x,y,audit) for x,y in ((b,b_run),(a,a_run),(a_run,b_run))]
        values = [pooled,aware,pooled-aware,fit_gain]
        rows.append(dict(group=g,page=page,additional_runs=n,runs=[ids for ids,_ in runs],gains=values))
        if n:
            groups[g].append((n,values))
    assert sum(n for rs in groups.values() for n,_ in rs) == data["support"]["additional_runs"]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i,m in enumerate(METRICS):
        ledger = []
        for g, entries in sorted(groups.items()):
            n = sum(k for k,_ in entries)
            gain = fsum(v[i] for _,v in entries)
            ledger.append(dict(group=g,glyphs=n,gain_bits=0. if abs(gain) <= n*1e-12 else gain))
        summaries[m] = sampler(ledger,seed)["summary"]
    return data | dict(summaries=summaries, sides=rows)


def evaluate(read, phase, audit):
    geom = read(f"results/E1420/{phase}.json.gz")
    annotated = read(f"results/E1401/{phase}.json.gz")
    assert geom["outcome"] == "PERSIST_GAIN" and annotated["outcome"] == "UNRESOLVED"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(inputs.corpus.frame_path(v))
        base.validate_frame(frame,split,folds,base.ALPHABET)
        prepared[v] = prepare(frame,geom["views"][v],annotated["views"][v],audit)
    if not all(d["support"]["passes"] for d,_ in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views={v:d for v,(d,_) in prepared.items()})
    views = {v:score(d,s,audit,1425000+i) for i,(v,(d,s)) in enumerate(prepared.items())}
    stats = [d["summaries"] for d in views.values()]
    attenuated = all(s[k]["mean"] > .01 and s[k]["low"] > 0 for s in stats for k in ("attenuation","aware_run"))
    residual = [s["aware_side"] for s in stats]
    if all(s["mean"] > .01 and s["low"] > 0 for s in residual):
        residual_label = "SIDE_GAIN"
    elif all(s["low"] >= -.01 and s["high"] <= .01 for s in residual):
        residual_label = "SMALL_GAP"
    else:
        residual_label = "UNRESOLVED"
    return dict(outcome="ATTENUATED" if attenuated else "UNRESOLVED",residual=residual_label,views=views)


def selfcheck(audit):
    cell = ("y",4,False)
    e = [(dict(label=l,fold=f), 3, cell, (False,False), q)
         for l,f,q in (("A",0,True), ("A",1,False), ("B",1,True))]
    t = fitting(e,audit)
    b,a = marginal(t[0],cell,"A",audit)
    assert b == .5 and abs(float(a)-4/9) < 1e-12
    p = [Fraction(1,3),Fraction(2,5)] if audit else [1/3,2/5]
    for j in (0,1):
        assert abs(float(sum(geometry.likelihoods(p,k,audit)[j] for k in range(3)))-1) < 1e-12
    test = [run_conditional([geometry.likelihoods(p,k,audit)]) for k in range(3)]
    assert abs(float(sum(side_comparison([test[i],test[j]],audit)[0] for i,j in product(range(3),repeat=2)))-1) < 1e-12
    assert all(side_comparison([t],audit)[0] == side_comparison([t],audit)[1] for t in test)
    owned = dict(runs=[[1,2]],gains=[0.,1.])
    assert json.loads(json.dumps(owned)) == owned
    row = dict(source_index=1,locus="l",page="p",group="g",fold=0)
    frame = [row | dict(line="ay b cy qa y")]
    targets = [[3,True,False,True]]
    geom = dict(records=[row | dict(targets=targets,q_count=1,scored_slots=1)],
                runs={"g":[dict(lines=[1])]},support=dict(links=0))
    labels = dict(literal=dict(records=[row | dict(label=None)]))
    data, sides = prepare(frame,geom,labels,audit)
    assert data["records"][0]["label"] is None and data["support"]["targets"] == 0 and not sides


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: cohort isolation, side marginals and JSON round trip verified")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start,consumed = time.monotonic(),[]
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=path,digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path,allowed[path],cap=CAP))
            result = evaluate(read,phase,audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p:base.sha(p)}
            base.near(result,base.readgz(p),"Currier-adjusted q side state")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output,result,True)
        summaries = {v:{k:d[k] for k in ("support","summaries") if k in d} for v,d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       residual=result.get("residual"),views=summaries,outputs={output:base.sha(output)},
                       sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']} residual={receipt['residual']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
