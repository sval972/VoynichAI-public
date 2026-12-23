"""Score shared substitution families with exactly matched word marginals."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
import json
from math import exp, fsum, log, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1369 as prior

base, archive, old = prior.base, prior.archive, prior.old
VIEWS = prior.VIEWS
OUT = "results/E1371"
REG = "data/metadata/E1371_registration.json"
METRICS = ("edit_redraw","exact_redraw","edit_exact")
RHO = F(1,4)
BG = 1-RHO


def kernel(counts,audit):
    index = prior.neighbor_index(set(counts),audit)
    rows = {}
    for a,neighbors in index.items():
        row = {}
        for b in neighbors:
            da,db = len(neighbors),len(index[b])
            if audit:
                flow = min(F(counts[a],da),F(counts[b],db))
                row[b] = flow/counts[a]
            else:
                row[b] = min(F(1),F(counts[b]*da,counts[a]*db))/da
        row[a] = 1-sum(row.values(),F())
        assert row[a]>=0 and sum(row.values())==1
        rows[a] = row
    for a,row in rows.items():
        assert all(counts[a]*p==counts[b]*rows[b][a] for b,p in row.items())
    return rows


def ratios(counts,rows):
    total = sum(counts.values())
    reverse = {w:{} for w in counts}
    for a,row in rows.items():
        for w,p in row.items():
            if p:
                reverse[w][a] = float(BG+RHO*p*F(total,counts[w]))
    return reverse


def integrated(words,counts,incoming,audit):
    if not words:
        return 0.
    active = set().union(*(incoming[w] for w in words))
    total = sum(counts.values())
    other = total-sum(counts[a] for a in active)
    assert other>=0
    bg = float(BG)
    order = sorted(active)
    if audit:
        posterior = [counts[a]/total for a in order]+[other/total]
        terms = []
        for w in words:
            row = incoming[w]
            values = [p*row.get(a,bg) for p,a in zip(posterior,order)]+[posterior[-1]*bg]
            mass = fsum(values)
            assert mass>0
            terms.append(log(mass))
            posterior = [x/mass for x in values]
        return fsum(terms)/log(2)
    multiplicities = Counter(words)
    terms = [log(counts[a]/total)+fsum(n*log(incoming[w].get(a,bg))
                                      for w,n in sorted(multiplicities.items())) for a in order]
    if other:
        terms.append(log(other/total)+len(words)*log(bg))
    top = max(terms)
    return (top+log(fsum(exp(x-top) for x in terms)))/log(2)


def prepare(frame,v,split,folds):
    identities = [old.u.admit(r,split) for r in frame]
    assert len(identities)==len({r["source_index"] for r in identities})==len({r["locus"] for r in identities})
    assert (len(identities),len({r["group"] for r in identities}))==((682,43) if v=="ZL_EVA" else (1575,45))
    assert all(r["fold"]==folds[r["group"]] for r in identities)
    tails = [old.u.words(r["line"])[1:] for r in frame]
    fits,coverage = {},[]
    for f in range(5):
        fit_groups = {r["group"] for r in frame if r["fold"]!=f}
        target_groups = {r["group"] for r in frame if r["fold"]==f}
        assert fit_groups.isdisjoint(target_groups) and target_groups
        counts = Counter(w for r,tail in zip(frame,tails) if r["fold"]!=f for w in tail)
        fits[f] = counts
    for r,tail in zip(frame,tails):
        known = [w for w in tail if w in fits[r["fold"]]]
        coverage.append((r["source_index"],r["fold"],r["group"],len(tail),known))
    support = dict(lines=len(coverage),slots=sum(n for _,_,_,n,_ in coverage),
                   known=sum(len(k) for _,_,_,_,k in coverage),
                   known_groups=len({g for _,_,g,_,k in coverage if k}),
                   multi_known=sum(len(k)>=2 for _,_,_,_,k in coverage))
    support["passes"] = (5*support["known"]>=3*support["slots"] and support["known"]>=1000
                         and support["known_groups"]>=25 and support["multi_known"]>=100)
    return identities,fits,coverage,support


def score(fits,coverage,audit,seed,budget):
    rows,meta = [],{}
    by_group = defaultdict(list)
    for f,counts in fits.items():
        budget()
        edit = kernel(counts,audit)
        copy = {w:{w:F(1)} for w in counts}
        ei,ci = ratios(counts,edit),ratios(counts,copy)
        meta[str(f)] = dict(vocabulary=len(counts),fitting_tokens=sum(counts.values()),
                            undirected_edges=sum(len(row)-1 for row in edit.values())//2)
        for j,fold,g,n,known in coverage:
            if fold!=f:
                continue
            ex = integrated(known,counts,ei,audit)
            cp = integrated(known,counts,ci,audit)
            if len(known)<=1:
                assert abs(ex)<1e-10 and abs(cp)<1e-10
                ex = cp = 0.
            row = dict(source_index=j,fold=f,group=g,slots=n,known=len(known),
                       edit_redraw=ex,exact_redraw=cp,edit_exact=ex-cp)
            rows.append(row)
            by_group[g].append(row)
        budget()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    groups = sorted(by_group.items())
    summaries = {k:sampler([dict(group=g,glyphs=sum(r["slots"] for r in rs),
                                gain_bits=fsum(r[k] for r in rs))
                            for g,rs in groups],seed)["summary"] for k in METRICS}
    return dict(rows=rows,fit=meta),summaries


def decide(summaries):
    def beats(r,k,sign=1):
        if sign==1:
            return r[k]["mean"]>.01 and r[k]["low"]>0
        return r[k]["mean"]<-.01 and r[k]["high"]<0
    if all(beats(r,"edit_redraw") and beats(r,"edit_exact") for r in summaries.values()):
        return "EDIT_WINS"
    if all(beats(r,"exact_redraw") and beats(r,"edit_exact",-1) for r in summaries.values()):
        return "EXACT_WINS"
    if all(beats(r,"edit_redraw",-1) and beats(r,"exact_redraw",-1) for r in summaries.values()):
        return "REDRAW_WINS"
    return "UNRESOLVED"


def run(read,audit,budget):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    data = {v:prepare(read(f"results/E1165/v1/{v}/frame.json.gz"),v,split,folds) for v in VIEWS}
    views = {v:dict(identity=ids,support=support) for v,(ids,_,_,support) in data.items()}
    result = dict(outcome="UNASSESSABLE_SUPPORT",views=views,summaries={})
    if not all(r["support"]["passes"] for r in views.values()):
        return result
    summaries = {}
    for i,(v,(_,fits,cases,_)) in enumerate(data.items()):
        records,summaries[v] = score(fits,cases,audit,1371000+i,budget)
        views[v].update(records)
    result.update(outcome=decide(summaries),summaries=summaries)
    return result


def selfcheck(audit):
    counts = Counter({"cat":5,"bat":3,"cot":2,"other":7})
    total = counts.total()
    rows = kernel(counts,audit)
    for w in counts:
        assert sum((n*rows[a].get(w,0) for a,n in counts.items()),F())==counts[w]
    incoming = ratios(counts,rows)
    for m in range(4):
        for words in product(counts,repeat=m):
            exact = F()
            for a,n in counts.items():
                term = F(n,total)
                for w in words:
                    term *= BG+RHO*rows[a].get(w,0)*F(total,counts[w])
                exact += term
            assert abs(integrated(words,counts,incoming,audit)-log2(exact))<1e-12


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed==prior.sources() and len(allowed)==2
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    if preflight:
        print(f"{phase}: exact family density, stationarity and single-slot fixtures passed")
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
            result = run(read,audit,budget)
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"shared substitution families")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<8*1024**2
        base.write(output,result,True)
        budget()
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
