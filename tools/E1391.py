"""Evaluate a boundary-selected transposition on unseen word interiors."""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1389 as calibration

base, archive = calibration.base, calibration.archive
history, old = calibration.previous, calibration.previous.prior
GLYPHS, ALPHABET = calibration.GLYPHS, calibration.ALPHABET
ROLES = {r:i for i,r in enumerate(history.ROLES)}
OUT = "results/E1391"
REG = "data/metadata/E1391_registration.json"


def sources():
    return {phase: inputs | base.SOURCES for phase,inputs in history.sources().items()}


def strict_pairs(word,audit):
    if audit:
        return [(word[i-1],word[i]) for i in range(2,len(word)-1)]
    core = word[1:-1]
    return list(zip(core,core[1:]))


def prepare(frame,prior,split,folds,audit):
    base.validate_frame(frame,split,folds,ALPHABET)
    identities = {r["source_index"]: r for r in prior["identities"]}
    events = history.inventory(prior)
    expected = {(sid,idx):(role,x,y) for sid,idx,_,_,_,role,x,y in events}
    observed = {}
    interior = []
    line_ledger = []
    for row in frame:
        sid = row["source_index"]
        ref = identities[sid]
        assert all(row[k] == ref[k] for k in ("locus","group","page","fold"))
        for (role,_,_),(_,idx,x,y) in old.boundary_events(row,audit):
            observed[sid,idx] = (role,x,y)
        before = len(interior)
        for w in row["line"].split(" "):
            interior.extend((row["group"],row["fold"],ref["label"],x,y) for x,y in strict_pairs(w,audit))
        line_ledger.append(ref | {"interior_pairs":len(interior)-before})
    assert set(identities) == {r["source_index"] for r in frame} and expected == observed
    choices = [p for p in prior["ledger"] if p["label"] == "B" and p["status"] in ("NON_QY","QY_CHANGES")]
    assert old.tally(choices) == prior["support"]["cohorts"]["B"]["all"]
    b_interior = [p for p in interior if p[2] == "B"]
    query_folds = sorted({p["fold"] for p in choices})
    folds_ok = query_folds == sorted({p[1] for p in b_interior}) == list(range(5))
    detail,candidates = {},{}
    for f in query_folds:
        donors = {label:[e for e in events if e[3] != f and e[4] == label] for label in ("A","B")}
        endpoints = {label:Counter(x for e in rs for x in e[-2:]) for label,rs in donors.items()}
        admitted = sorted(x for x in ALPHABET if all(c[x] >= 25 for c in endpoints.values()))
        candidates[f] = list(combinations(admitted,2))
        detail[str(f)] = dict(a_boundaries=len(donors["A"]),b_choices=sum(p["fold"]!=f for p in choices),
                              a_interior=sum(k!=f and label=="A" for _,k,label,_,_ in interior),
                              b_interior=sum(k!=f and label=="B" for _,k,label,_,_ in interior),
                              candidates=len(candidates[f]))
    support = dict(boundary_choices=len(choices),boundary_groups=len({r["group"] for r in choices}),
                   interior_pairs=len(b_interior),interior_groups=len({r[0] for r in b_interior}),folds=query_folds,
                   fitting=detail)
    support["passes"] = (folds_ok and len(choices)>=300 and len(b_interior)>=1000 and
                         min(support["boundary_groups"],support["interior_groups"])>=10 and
                         all(s["candidates"] and min(s[k] for k in ("a_boundaries","b_choices","a_interior","b_interior"))>=200
                             for s in detail.values()))
    return support,events,choices,interior,candidates,line_ledger


def permutation(swap):
    order = np.arange(len(ALPHABET))
    if swap:
        i,j = (GLYPHS[x] for x in swap)
        order[i],order[j] = order[j],order[i]
    return order


def probability(weights, indices, order, audit):
    r,a,x,b,y = indices
    a,x,b,y = (order[z] for z in (a,x,b,y))
    forward = weights[r,a,x]*weights[r,b,y]
    backward = weights[r,a,y]*weights[r,b,x]
    return 1/(1+backward/forward) if audit else forward/(forward+backward)


def boundary_data(rows):
    indices = np.array([(ROLES[p["role"]],*(GLYPHS[x] for side in ("left","right") for x in p[side][2:]))
                        for p in rows],dtype=int).reshape((-1,5)).T
    groups = [p["group"] for p in rows]
    counts = Counter(groups)
    weights = np.array([1/(len(counts)*counts[g]) for g in groups])
    return indices,groups,weights


def choose(weights, rows, candidates, audit):
    indices,_,group_weights = boundary_data(rows)
    identity = probability(weights,indices,permutation(None),audit)
    results = {swap:float(group_weights @ np.log2(probability(weights,indices,permutation(swap),audit)/identity))
               for swap in candidates}
    best = max(results.values())
    choice = min(swap for swap,s in results.items() if best-s <= 1e-9) if best > .01 else None
    return choice,[[*swap,score] for swap,score in sorted(results.items())]


def interior_weights(events,fold,label,audit):
    if audit:
        counts = Counter((a,b) for _,_,c,a,b in events if c==label)
        counts -= Counter((a,b) for _,f,c,a,b in events if c==label and f==fold)
    else:
        counts = Counter((a,b) for _,f,c,a,b in events if c==label and f!=fold)
    return np.array([[counts[a,b] for b in ALPHABET] for a in ALPHABET],dtype=float)


def aggregate(groups,audit,seed):
    sampler = base.reference_bootstrap if audit else base.bootstrap
    return sampler([dict(group=g,glyphs=n,gain_bits=float(s)) for g,(n,s) in sorted(groups.items())],seed)["summary"]


def evaluate_view(prepared,original,audit,index,budget):
    support,events,choices,interior,candidates,line_ledger = prepared
    folds = support["folds"]
    tables = old.fitted_tables([(g,f,l,r,a,b) for _,_,g,f,l,r,a,b in events],folds,audit)
    for f,c in tables.items():
        assert [[*key,n] for key,n in sorted(c.items())] == original["fits"][str(f)]
    mapping = {}
    groups = {k:defaultdict(lambda:[0,0.]) for k in ("boundary","interior")}
    for f in folds:
        budget()
        weights = np.stack([calibration.matrix(tables[f],"A",role) for role in ROLES]) + .5
        choice, scores = choose(weights,[p for p in choices if p["fold"]!=f],candidates[f],audit)
        order = permutation(choice)
        mapping[str(f)] = dict(selected=list(choice) if choice else None,training_scores=scores)
        indices,group_list,_ = boundary_data([p for p in choices if p["fold"]==f])
        delta = np.log2(probability(weights,indices,order,audit)/probability(weights,indices,permutation(None),audit))
        for g,d in zip(group_list,delta,strict=True):
            total = groups["boundary"][g]
            total[0] += 1
            total[1] += d
        a,b = (interior_weights(interior,f,label,audit) for label in ("A","B"))
        left,right = b.sum(axis=1)+.5,b.sum(axis=0)+.5
        left,right = left/left.sum(),right/right.sum()
        baseline = calibration.calibrate(a+.5,left,right,audit)
        mapped = calibration.calibrate(a[np.ix_(order,order)]+.5,left,right,audit)
        ratio = np.log2(mapped/baseline)
        for g,k,label,x,y in interior:
            if k==f and label=="B":
                total = groups["interior"][g]
                total[0] += 1
                total[1] += ratio[GLYPHS[x],GLYPHS[y]]
    assert sum(n for n,_ in groups["boundary"].values()) == support["boundary_choices"]
    assert sum(n for n,_ in groups["interior"].values()) == support["interior_pairs"]
    summaries = {k:aggregate(rows,audit,1391000+index) for k,rows in groups.items()}
    return dict(support=support,line_ledger=line_ledger,mapping=mapping,summaries=summaries,
                groups={k:dict(rs) for k,rs in groups.items()})


def evaluate(read,phase,audit,budget):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    original = read(f"results/E1387/{phase}.json.gz")["views"]
    prepared = {v:prepare(read(f"results/E1165/v1/{v}/frame.json.gz"),original[v],split,folds,audit) for v in base.VIEWS}
    if not all(p[0]["passes"] for p in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views={v:dict(support=p[0],line_ledger=p[-1]) for v,p in prepared.items()})
    views = {v:evaluate_view(p,original[v],audit,i,budget) for i,(v,p) in enumerate(prepared.items())}
    repeated = []
    for d in views.values():
        counts = Counter(tuple(r["selected"]) for r in d["mapping"].values() if r["selected"])
        repeated.append({s for s,n in counts.items() if n>=4})
    stable = sorted(set.intersection(*repeated))
    outcome = "UNRESOLVED"
    if all(r["summaries"]["boundary"]["mean"]>.01 and r["summaries"]["boundary"]["low"]>0 for r in views.values()):
        if stable and all(r["summaries"]["interior"]["mean"]>.01 and r["summaries"]["interior"]["low"]>0 for r in views.values()):
            outcome = "TRANSFER"
        elif all(r["summaries"]["interior"]["high"]<=.01 for r in views.values()):
            outcome = "BOUNDARY_LIMITED"
    return dict(outcome=outcome,views=views,stable=[list(s) for s in stable])


def selfcheck(audit):
    assert strict_pairs("qokeedy",audit) == [("o","k"),("k","e"),("e","e"),("e","d")]
    assert strict_pairs("qoy",audit) == []
    weights = np.ones((len(ROLES),len(ALPHABET),len(ALPHABET)))
    row = dict(role="SECOND",group="g",left=[0,1,"a","a"],right=[1,1,"b","b"])
    indices,_,_ = boundary_data([row])
    assert probability(weights,indices,permutation(None),audit)[0] == .5
    assert choose(weights,[row],[("a","c")],audit)[0] is None
    weights[ROLES["SECOND"],GLYPHS["c"],GLYPHS["c"]] = 10
    assert choose(weights,[row],[("a","c"),("a","d")],audit)[0] == ("a","c")
    flip = dict(row,left=[0,1,"a","b"],right=[1,1,"b","a"])
    transformed = permutation(("a","c"))
    assert abs(probability(weights,indices,transformed,audit)[0] +
               probability(weights,boundary_data([flip])[0],transformed,audit)[0] - 1) < 1e-12


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p)==h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: planted swap, identity and strict interior fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start, consumed = time.monotonic(), []
    cap = 4*1024**2

    def budget():
        assert time.monotonic()-start < 90

    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(path):
                budget()
                assert path in allowed and path not in consumed
                journal.write(json.dumps(dict(path=path,digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path,allowed[path],cap=cap))

            result = evaluate(read,phase,audit,budget)
        budget()
        assert set(consumed) == set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p:base.sha(p)}
            base.near(result,base.readgz(p),"boundary-selected recoding")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < cap
        base.write(output,result,True)
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       stable=result.get("stable",[]),views={v:{k:d[k] for k in ("support","summaries") if k in d} |
                           {"selected":{f:r["selected"] for f,r in d.get("mapping",{}).items()}}
                           for v,d in result["views"].items()},outputs={output:base.sha(output)},
                       sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
