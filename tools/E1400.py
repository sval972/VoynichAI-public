"""Test local persistence of size-adjusted word-length spread."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import permutations, product
import json
from math import sqrt
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1397 as previous, E1363 as geometry

base, archive = previous.base, previous.archive
OUT = "results/E1400"
REG = "data/metadata/E1400_registration.json"
CLOSURES = ("data/metadata/E1397_exposure_and_closure.json","data/metadata/E1361_exposure_and_closure.json")
SCALE = 1_000_000
MAX_LENGTH = 64


def sources():
    seals = [base.load(p) for p in CLOSURES]
    assert all(r["closed"] and r["auditor"]["status"]=="AUDIT_PASS" for r in seals)
    return {phase:seals[0][phase]["outputs"] | seals[1][phase]["outputs"] for phase in ("producer","auditor")}


def coefficient_tables(p,ks,max_g,audit):
    """Coefficients of mass and the first two unnormalized moments of S."""
    x = np.arange(len(p),dtype=float)
    marked = p*x*x
    squared = marked*x*x

    def conv(a,b):
        return np.convolve(a,b)[:max_g+1]

    rows = {}
    if audit:
        powers = [np.ones(1)]
        for k in range(1,max(ks)+1):
            powers.append(conv(powers[-1],p))
        for k in ks:
            b = k*conv(powers[k-1],marked)
            c = k*conv(powers[k-1],squared)
            if k>=2:
                c += k*(k-1)*conv(conv(powers[k-2],marked),marked)
            rows[k] = (powers[k],b,c)
    else:
        a,b,c = np.ones(1),np.zeros(1),np.zeros(1)
        for k in range(1,max(ks)+1):
            a,b,c = conv(a,p),conv(b,p)+conv(a,marked),conv(c,p)+2*conv(b,marked)+conv(a,squared)
            if k in ks:
                rows[k] = (a,b,c)
    return rows


def normalized_score(lengths,tables):
    k,g = len(lengths),sum(lengths)
    observed = sum(x*x for x in lengths)
    a,b,c = (float(arr[g]) for arr in tables[k])
    assert a>0
    mean = b/a
    variance = c/a-mean*mean
    if g<=k+1 or g>=MAX_LENGTH*k-1 or k==1:
        assert abs(mean-observed)<1e-8 and abs(variance)<1e-6
        return None
    assert variance>0
    return round(SCALE*(observed-mean)/sqrt(variance))


def fit_counts(rows,audit):
    if audit:
        counts = defaultdict(Counter)
        for row in rows:
            counts[row["fold"]].update(row["lengths"])
        total = sum(counts.values(),Counter())
        return {f:total-counts[f] for f in range(5)}
    return {f:Counter(x for r in rows if r["fold"]!=f for x in r["lengths"]) for f in range(5)}


def segments(ids,by_index):
    paths = [[]]
    for sid in ids:
        if by_index[sid]["score_micro"] is None:
            if paths[-1]:
                paths.append([])
        else:
            paths[-1].append(sid)
    return [p for p in paths if p]


def prepare(lengths,geometry_data,audit,budget):
    rows = lengths["lines"]
    counts = fit_counts(rows,audit)
    records = {}
    for f,table in counts.items():
        budget()
        query = [r for r in rows if r["fold"]==f]
        assert query and all(all(1<=n<=MAX_LENGTH for n in r["lengths"]) for r in query)
        weight = np.array([0]+[2*table[n]+1 for n in range(1,MAX_LENGTH+1)],dtype=float)
        tables = coefficient_tables(weight/weight.sum(),{len(r["lengths"]) for r in query},max(sum(r["lengths"]) for r in query),audit)
        for row in query:
            ns = row["lengths"]
            identity = {k:row[k] for k in ("source_index","locus","group","page","fold")}
            records[row["source_index"]] = identity | dict(words=len(ns),glyphs=sum(ns),squared=sum(x*x for x in ns),
                                                          score_micro=normalized_score(ns,tables))
    kept,original,mobile = Counter(),Counter(),Counter()
    runs,visited = {},set()
    for g,paths in sorted(geometry_data["ledger"].items()):
        runs[g] = []
        for path in paths:
            ids = path["source_indices"]
            for sid,locus,glyphs in zip(ids,path["loci"],path["lengths"],strict=True):
                r = records[sid]
                assert sid not in visited and (r["locus"],r["group"],r["glyphs"])==(locus,g,glyphs)
                visited.add(sid)
            original[g] += len(ids)-1
            admitted = segments(ids,records)
            for chunk in admitted:
                n = len(chunk)-1
                kept[g] += n
                if len({records[sid]["score_micro"] for sid in chunk[1:-1]})>=2:
                    mobile[g] += n
            runs[g].append(dict(original=ids,segments=admitted))
    assert dict(original)==geometry_data["links"] and visited==records.keys()
    info = dict(lines=len(records),deterministic=sum(r["score_micro"] is None for r in records.values()),
                original_links=original.total(),links=kept.total(),linked_groups=sum(n>0 for n in kept.values()),
                mobile_links=mobile.total(),mobile_groups=sum(n>0 for n in mobile.values()))
    info["passes"] = info["links"]>=100 and info["linked_groups"]>=15 and info["mobile_links"]>=40 and info["mobile_groups"]>=10
    return dict(support=info,runs=runs,identities=[records[k] for k in sorted(records)],
                fitting_counts={str(f):{str(k):n for k,n in sorted(t.items())} for f,t in counts.items()}),records,kept


def score(prepared,audit,seed):
    view,records,kept = prepared
    groups = {}
    for g,paths in view["runs"].items():
        sums = dict.fromkeys(geometry.METRICS,F())
        for run in paths:
            details = []
            for chunk in run["segments"]:
                scores = [records[sid]["score_micro"] for sid in chunk]
                result = geometry.contrasts(scores,audit)
                for key,x in result.items():
                    sums[key] += x
                details.append({k:str(x) for k,x in result.items()})
            run["contrasts_micro"] = details
        if kept[g]:
            assert sums["full"]==sums["endpoint"]+sums["residual"]
            groups[g] = sums
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {key:sampler([dict(group=g,glyphs=kept[g],gain_bits=float(t[key]/SCALE))
                               for g,t in sorted(groups.items())],seed)["summary"] for key in geometry.METRICS}
    return view | dict(summaries=summaries,group_totals={g:{k:str(x) for k,x in t.items()} for g,t in groups.items()})


def evaluate(lengths,runs,audit,budget):
    prepared = {v:prepare(lengths["views"][v]["literal"],runs["views"][v],audit,budget) for v in base.VIEWS}
    if not all(r[0]["support"]["passes"] for r in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views={v:p[0] for v,p in prepared.items()})
    views = {v:score(p,audit,1400000+i) for i,(v,p) in enumerate(prepared.items())}
    vals = [v["summaries"]["residual"] for v in views.values()]
    outcome = "UNRESOLVED"
    if all(s["mean"]>.15 and s["low"]>0 for s in vals):
        outcome = "LOCAL_SIMILARITY"
    elif all(s["mean"]<-.15 and s["high"]<0 for s in vals):
        outcome = "LOCAL_ALTERNATION"
    elif all(s["low"]>=-.15 and s["high"]<=.15 for s in vals):
        outcome = "SMALL_RESIDUAL"
    return dict(outcome=outcome,views=views)


def selfcheck(audit):
    p = np.array([0.,.25,.5,.25])
    rows = coefficient_tables(p,{1,2,3},9,audit)
    for k,table in rows.items():
        brute = np.zeros((3,3*k+1))
        for xs in product(range(1,4),repeat=k):
            s = sum(x*x for x in xs)
            brute[:,sum(xs)] += np.prod([p[x] for x in xs])*np.array([1,s,s*s])
        assert np.allclose(table,brute,rtol=0,atol=1e-12)
    assert normalized_score([1,1,2],rows) is None
    assert normalized_score([1,1,3],rows)>0>normalized_score([1,2,2],rows)
    lookup = {i:{"score_micro":None if i==2 else i} for i in range(5)}
    assert segments(list(lookup),lookup)==[[0,1],[3,4]]
    ns = [3,9,4,10]
    expected = F(sum(sum(abs(a-b) for a,b in zip(t,t[1:])) for t in
                 ([ns[0],*s,ns[-1]] for s in permutations(ns[1:-1]))),2)
    assert geometry.contrasts(ns,audit)["residual"]==expected-sum(abs(a-b) for a,b in zip(ns,ns[1:]))


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed==sources()[phase] and all(base.sha(p)==h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: conditional moments, exact shuffle and no-bridge checks passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start,consumed = time.monotonic(),[]
    cap = 4*1024**2

    def budget():
        assert time.monotonic()-start<90

    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(n):
                budget()
                p = f"results/E{n}/{phase}.json.gz"
                assert p in allowed and p not in consumed
                journal.write(json.dumps(dict(path=p,digest=allowed[p]))+"\n")
                journal.flush()
                consumed.append(p)
                return json.loads(archive.read_once(p,allowed[p],cap=cap))

            result = evaluate(read(1397),read(1361),audit,budget)
        budget()
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"linked length dispersion")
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
