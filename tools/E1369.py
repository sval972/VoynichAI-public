"""Compare fixed-position and spread substitution triads at fixed word pools."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
import json
from math import comb, fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1367 as prior

base, archive, old = prior.base, prior.archive, prior.old
VIEWS = prior.prior.VIEWS
OUT = "results/E1369"
REG = "data/metadata/E1369_registration.json"
METRICS = ("focus_base","spread_base","focus_spread","observed","expected")


def sources():
    prior_sources = base.load(old.LIST)["sources"]
    return {p:prior_sources[p] for p in (f"results/E1165/v1/{v}/frame.json.gz" for v in VIEWS)}


def neighbor_index(words,audit):
    if audit:
        by_length = defaultdict(set)
        for w in words:
            by_length[len(w)].update(w)
        return {w:{candidate:i for i,a in enumerate(w) for b in by_length[len(w)] if a!=b
                   if (candidate:=w[:i]+b+w[i+1:]) in words} for w in words}
    buckets = defaultdict(list)
    for w in sorted(words):
        for i in range(len(w)):
            buckets[i,w[:i],w[i+1:]].append(w)
    output = {w:{} for w in words}
    for (i,_,_),members in buckets.items():
        for a,b in combinations(members,2):
            assert b not in output[a]
            output[a][b] = i
            output[b][a] = i
    return output


def baseline(sites,audit):
    counts = Counter(sites)
    n = counts.total()
    assert n>=2
    if audit:
        same = sum(k*(k-1) for k in counts.values())
        return F(same,n*(n-1))
    return F(sum(comb(k,2) for k in counts.values()),comb(n,2))


def outcomes(neighbors,types,audit):
    local = sorted(neighbors.keys() & types)
    if len(local)<2:
        return 0,0,F()
    pairs = comb(len(local),2)
    if audit:
        equal = 0
        for a,b in combinations(local,2):
            distance = sum(x!=y for x,y in zip(a,b,strict=True))
            assert distance==1+(neighbors[a]!=neighbors[b])
            equal += distance==1
    else:
        equal = sum(comb(k,2) for k in Counter(neighbors[w] for w in local).values())
    p = baseline(neighbors.values(),audit)
    assert (p!=0 or equal==0) and (p!=1 or equal==pairs)
    return pairs,equal,p


def group_data(lines,audit):
    pool = set().union(*lines)
    index = neighbor_index(pool,audit)
    support = Counter(lines=len(lines))
    bins = defaultdict(lambda:[0,0])
    for types in lines:
        for root in sorted(types):
            n,y,p = outcomes(index[root],types,audit)
            if not n:
                continue
            support["total_wedges"] += n
            support["anchor_lines"] += 1
            if p in (0,1):
                support["deterministic"] += n
                support["deterministic_same"] += y
                continue
            support["informative"] += n
            support["informative_anchor_lines"] += 1
            bins[p][0] += n
            bins[p][1] += y
    return dict(support=dict(support),bins={str(p):values for p,values in sorted(bins.items())})


def scores(group):
    out = defaultdict(list)
    for p,(n,y) in group["bins"].items():
        p = F(p)
        focus,spread = 2*p/(1+p),p/(2-p)
        gain_focus = y*log2(focus/p)+(n-y)*log2((1-focus)/(1-p))
        gain_spread = y*log2(spread/p)+(n-y)*log2((1-spread)/(1-p))
        out["focus_base"].append(gain_focus)
        out["spread_base"].append(gain_spread)
        out["focus_spread"].append(gain_focus-gain_spread)
        out["observed"].append(y)
        out["expected"].append(float(n*p))
    return {k:fsum(out[k]) for k in METRICS}


def prepare(frame,split,audit,v):
    groups = defaultdict(list)
    ids = [old.u.admit(r,split) for r in frame]
    assert len(ids)==len({r["source_index"] for r in ids})==len({r["locus"] for r in ids})
    for r in frame:
        groups[r["group"]].append(set(old.u.words(r["line"])[1:]))
    assert (len(ids),len(groups))==((682,43) if v=="ZL_EVA" else (1575,45))
    result = {g:group_data(rows,audit) for g,rows in sorted(groups.items())}
    n = sum(r["support"].get("informative",0) for r in result.values())
    anchors = sum(r["support"].get("informative_anchor_lines",0) for r in result.values())
    total = sum(r["support"].get("total_wedges",0) for r in result.values())
    ng = sum(r["support"].get("informative",0)>0 for r in result.values())
    support = dict(wedges=total,informative=n,anchor_lines=anchors,groups=ng,
                   deterministic_same=sum(r["support"].get("deterministic_same",0) for r in result.values()),
                   passes=n>=40 and anchors>=25 and ng>=10)
    return dict(groups=result,support=support,identity=ids)


def summarize(groups,audit,seed):
    rows = {g:(r["support"]["informative"],scores(r)) for g,r in groups.items() if r["bins"]}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    return {k:sampler([dict(group=g,glyphs=n,gain_bits=x[k]) for g,(n,x) in rows.items()],seed)["summary"]
            for k in METRICS}


def run(read,audit):
    split = base.load("data/metadata/folio_split.json")
    views = {v:prepare(read(f"results/E1165/v1/{v}/frame.json.gz"),split,audit,v) for v in VIEWS}
    result = dict(outcome="UNASSESSABLE_SUPPORT",views=views,summaries={})
    if not all(r["support"]["passes"] for r in views.values()):
        return result
    summaries = {v:summarize(r["groups"],audit,1369000+i) for i,(v,r) in enumerate(views.items())}
    outcome = "UNRESOLVED"
    if all(s[k]["mean"]>.01 and s[k]["low"]>0 for s in summaries.values()
           for k in ("focus_base","focus_spread")):
        outcome = "FOCUS_WINS"
    elif all(s["spread_base"]["mean"]>.01 and s["spread_base"]["low"]>0
             and s["focus_spread"]["mean"]<-.01 and s["focus_spread"]["high"]<0 for s in summaries.values()):
        outcome = "SPREAD_WINS"
    result.update(outcome=outcome,summaries=summaries)
    return result


def selfcheck(audit):
    words = {"cat","bat","rat","cot","cab","cats"}
    idx = neighbor_index(words,audit)
    assert idx["cat"]=={"bat":0,"rat":0,"cot":1,"cab":2}
    assert outcomes(idx["cat"],words,audit)==(6,1,F(1,6))
    assert outcomes(idx["cat"],{"cat","bat","rat"},audit)==(1,1,F(1,6))
    assert outcomes(idx["cat"],{"cat","bat","cot"},audit)==(1,0,F(1,6))
    assert outcomes(idx["cat"],{"cat","cot"},audit)==(0,0,0)
    assert scores(dict(bins={"1/6":[1,1]}))["focus_base"]>0
    assert scores(dict(bins={"1/6":[1,0]}))["spread_base"]>0


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed==sources() and len(allowed)==2
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    if preflight:
        print(f"{phase}: substitution-index and triad likelihood fixtures passed")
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
                return json.loads(archive.read_once(p,allowed[p],cap=4*1024**2))
            result = run(read,audit)
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"substitution site triads")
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
