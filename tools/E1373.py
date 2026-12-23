"""Test simultaneous repeat and substitution moment compatibility at all strengths."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product
import json
from math import comb, fsum
from pathlib import Path
import sys
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1372 as gen

prior = gen.prior
base, archive = gen.base,gen.archive
VIEWS = gen.VIEWS
OUT = "results/E1373"
REG = "data/metadata/E1373_registration.json"
CLOSURE = "data/metadata/E1372_exposure_and_closure.json"
METRICS = ("repeats","substitution")


def sources():
    c = base.load(CLOSURE)
    assert c["closed"] and c["auditor"]["status"]=="AUDIT_PASS"
    return {p:prior.prior.sources() | c[p]["outputs"] for p in ("producer","auditor")}


def pair_moments(counts,kernel,audit):
    total = counts.total()
    base_repeat = F(sum(n*n for n in counts.values()),total**2)
    if audit:
        base_sub = F(2*sum(counts[a]*counts[b] for a in kernel for b in kernel[a] if b>a),total**2)
    else:
        base_sub = F(sum(counts[a]*counts[b] for a in kernel for b in kernel[a] if b!=a),total**2)
    repeats,subs = [],[]
    for a,row in sorted(kernel.items()):
        if audit:
            eq = fsum(float(x)**2 for x in row.values())
            sub = fsum(2*float(row[b])*float(row[c]) for b,c in combinations(row,2)
                       if gen.pool.prior.edit(b,c,True))
        else:
            eq = float(sum((p*p for p in row.values()),F()))
            sub = float(sum((p*q for b,p in row.items() for c,q in row.items()
                             if c!=b and c in kernel[b]),F()))
        repeats.append(eq*counts[a]/total)
        subs.append(sub*counts[a]/total)
    return [[float(base_repeat),float(base_sub)],[fsum(repeats),fsum(subs)]]


def interval(intercept,slope,observed,margin):
    if not slope:
        return [0.,1.] if abs(intercept-observed)<=margin else None
    left,right = sorted(((observed-margin-intercept)/slope,(observed+margin-intercept)/slope))
    left,right = max(0.,left),min(1.,right)
    return [left,right] if left<=right else None


def minimum(obs,start,end,audit):
    slopes = [b-a for a,b in zip(start,end)]
    if audit:
        lo,hi = 0.,max(abs(a-y) for a,y in zip(start,obs))
        for _ in range(42):
            margin = (lo+hi)/2
            bands = [interval(a,b,y,margin) for a,b,y in zip(start,slopes,obs)]
            if all(bands) and max(b[0] for b in bands)<=min(b[1] for b in bands):
                hi = margin
            else:
                lo = margin
        return hi
    signed = [(sign*(a-y),sign*b) for a,b,y in zip(start,slopes,obs) for sign in (-1,1)]
    choices = [0.,1.]
    for (a,b),(c,d) in combinations(signed,2):
        if b!=d:
            t = (c-a)/(b-d)
            if 0<t<1:
                choices.append(t)
    return min(max(a+b*t for a,b in signed) for t in choices)


def summaries(groups,audit,seed):
    matrix = [[*r["observed"],*r["start"],*r["end"]] for r in groups.values()]
    n = len(matrix)
    arr = np.asarray(matrix)
    rng = np.random.Generator(np.random.PCG64(seed))
    indices = rng.integers(0,n,size=(2000,n))
    if audit:
        means = [[fsum(matrix[i][j] for i in ids)/n for j in range(6)] for ids in indices.tolist()]
    else:
        means = arr[indices].mean(axis=1).tolist()
    point = [fsum(col)/n for col in zip(*matrix)]
    obs,start,end = point[:2],point[2:4],point[4:]
    values = sorted(minimum(row[:2],row[2:4],row[4:],audit) for row in means)
    low,high = (float(np.quantile(values,q)) for q in (.025,.975))
    bands = {k:interval(a,b-a,y,2) for k,a,b,y in zip(METRICS,start,end,obs)}
    return dict(observed=dict(zip(METRICS,obs)),start=dict(zip(METRICS,start)),end=dict(zip(METRICS,end)),
                squared_strength_intervals=bands,minimum=minimum(obs,start,end,audit),low=low,high=high)


def run_view(frame,parent,v,audit,budget):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    _,fits,coverage,support = prior.prepare(frame,v,split,folds)
    assert support["passes"]
    observed = gen.metrics([(r["group"],[w if w in fits[r["fold"]] else None
                           for w in prior.old.u.words(r["line"])[1:]]) for r in frame],audit)
    assert observed==parent["observed"]
    table = {}
    for f,counts in fits.items():
        table[str(f)] = pair_moments(counts,prior.kernel(counts,audit),audit)
        budget()
    groups = {}
    opp = defaultdict(lambda:[0,0])
    for _,f,g,n,known in coverage:
        assert folds[g]==f
        opp[g][0] += comb(n,2)
        opp[g][1] += comb(len(known),2)
    for g,row in observed["groups"].items():
        den,k = opp[g]
        assert row["pairs"]==den and 0<=k<=den
        start,end = table[str(folds[g])]
        groups[g] = dict(total_pairs=den,known_pairs=k,observed=[1000*row[m]/den for m in METRICS],
                         start=[1000*k*p/den for p in start],end=[1000*k*p/den for p in end])
    return dict(groups=groups,fold_endpoints=table,lines=support["lines"])


def run(read,phase,audit,budget):
    parent = read(f"{gen.OUT}/{phase}.json.gz")
    views = {v:run_view(read(f"results/E1165/v1/{v}/frame.json.gz"),parent["views"][v],v,audit,budget)
             for v in VIEWS}
    summaries_by_view = {v:summaries(x["groups"],audit,1373000+i)
                         for i,(v,x) in enumerate(views.items())}
    vals = list(summaries_by_view.values())
    outcome = "UNRESOLVED"
    if all(r["minimum"]>2 and r["low"]>2 for r in vals):
        outcome = "BOTH_INCOMPATIBLE"
    elif all(r["minimum"]<=2 and r["high"]<=2 for r in vals):
        outcome = "BOTH_WITHIN_MARGIN"
    return dict(outcome=outcome,views=views,summaries=summaries_by_view)


def selfcheck(audit):
    counts = gen.Counter({"at":2,"ab":3,"bb":1,"zz":2})
    total = counts.total()
    kernel = prior.kernel(counts,audit)
    start,end = pair_moments(counts,kernel,audit)
    for metric in (0,1):
        predicate = (lambda x,y:x==y) if metric==0 else (lambda x,y:gen.pool.prior.edit(x,y,True))
        for t in (F(0),F(1,4),F(1)):
            direct = F()
            for a,n in counts.items():
                q = {w:(1-t)*F(k,total)+t*kernel[a].get(w,0) for w,k in counts.items()}
                direct += F(n,total)*sum(q[x]*q[y] for x,y in product(q,repeat=2) if predicate(x,y))
            assert abs(float(direct)-(start[metric]+float(t*t)*(end[metric]-start[metric])))<1e-12
    assert abs(minimum([0,10],[0,0],[10,10],audit)-5)<1e-10
    assert abs(minimum([12,4],[0,0],[10,10],audit)-4)<1e-10
    assert minimum([4,6],[0,0],[8,12],audit)<1e-10
    assert interval(3,-2,2,.5)==[.25,.75] and interval(3,0,0,2) is None


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    assert reg["sources"]==sources()
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    allowed = reg["sources"][phase]
    assert len(allowed)==3
    if preflight:
        print(f"{phase}: exact invented moments and whole-segment fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start = time.monotonic()
    consumed = []
    def budget():
        assert time.monotonic()-start<60
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(p):
                budget()
                assert p in allowed and p not in consumed
                journal.write(json.dumps(dict(path=p,digest=allowed[p]))+"\n")
                journal.flush()
                consumed.append(p)
                return json.loads(archive.read_once(p,allowed[p],cap=4*1024**2))
            result = run(read,phase,audit,budget)
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"family moment compatibility")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<4*1024**2
        base.write(output,result,True)
        budget()
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       summaries=result["summaries"],outputs={output:base.sha(output)},
                       sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
