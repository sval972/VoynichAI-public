"""Compare edge and interior co-occurrence of exact substitution relatives."""
from collections import Counter, defaultdict
from fractions import Fraction as F
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1369 as prior

base, archive, old = prior.base, prior.archive, prior.old
VIEWS = prior.VIEWS
OUT = "results/E1370"
REG = "data/metadata/E1370_registration.json"
METRICS = ("edge_base","inner_base","edge_inner","observed","expected","excess")


def weights(index,lines,root,audit,prevalence):
    sums = [0,0]
    for w,position in index[root].items():
        edge = position in (0,len(root)-1)
        n = sum(w in line for line in lines) if audit else prevalence[w]
        assert n>0
        sums[int(edge)] += n
    return tuple(sums)


def group_data(lines,audit):
    pool = set().union(*lines)
    index = prior.neighbor_index(pool,audit)
    prevalence = Counter(w for line in lines for w in line)
    bins = defaultdict(lambda:[0,0])
    support = Counter(lines=len(lines))
    for line in lines:
        for root in sorted(line):
            if len(root)<3:
                continue
            local = index[root].keys() & line
            if not local:
                continue
            i,e = weights(index,lines,root,audit,prevalence)
            n = len(local)
            y = sum(index[root][w] in (0,len(root)-1) for w in local)
            if audit:
                for w in local:
                    positions = [j for j,(a,b) in enumerate(zip(root,w,strict=True)) if a!=b]
                    assert positions==[index[root][w]]
            support["total"] += n
            support["edge_total"] += y
            if not i or not e:
                assert y==(n if e else 0)
                support["deterministic"] += n
                continue
            support["informative"] += n
            support["edge"] += y
            support["interior"] += n-y
            label = f"{i}/{e}"
            bins[label][0] += n
            bins[label][1] += y
    assert support["total"]%2==0 and support["edge_total"]%2==0
    return dict(support=dict(support),bins=dict(sorted(bins.items())))


def group_scores(group,audit):
    parts = defaultdict(list)
    for key,(n,y) in group["bins"].items():
        i,e = map(int,key.split("/"))
        p = F(e,e+i)
        if audit:
            # Ratio of the tilted likelihood to the unmodified likelihood.
            gain_edge = y+n*log2(F(e+i,2*e+i))
            gain_inner = (n-y)+n*log2(F(e+i,e+2*i))
        else:
            edge,inner = 2*p/(1+p),p/(2-p)
            gain_edge = y*log2(edge/p)+(n-y)*log2((1-edge)/(1-p))
            gain_inner = y*log2(inner/p)+(n-y)*log2((1-inner)/(1-p))
        parts["edge_base"].append(gain_edge)
        parts["inner_base"].append(gain_inner)
        parts["edge_inner"].append(gain_edge-gain_inner)
        parts["observed"].append(y)
        parts["expected"].append(float(n*p))
        parts["excess"].append(float(y-n*p))
    return {k:fsum(parts[k]) for k in METRICS}


def prepare(frame,split,audit,v):
    ids = [old.u.admit(r,split) for r in frame]
    assert len(ids)==len({r["source_index"] for r in ids})==len({r["locus"] for r in ids})
    by_group = defaultdict(list)
    for r in frame:
        by_group[r["group"]].append(set(old.u.words(r["line"])[1:]))
    assert (len(ids),len(by_group))==((682,43) if v=="ZL_EVA" else (1575,45))
    groups = {g:group_data(ls,audit) for g,ls in sorted(by_group.items())}
    counts = [Counter(r["support"]) for r in groups.values()]
    fields = ("total","edge_total","deterministic","informative","edge","interior")
    support = {k:sum(r[k] for r in counts) for k in fields}
    support.update(groups=sum(r["informative"]>0 for r in counts),
                   edge_groups=sum(r["edge"]>0 for r in counts),
                   interior_groups=sum(r["interior"]>0 for r in counts))
    support["passes"] = (support["informative"]>=60 and support["groups"]>=12
                         and min(support["edge"],support["interior"])>=12
                         and min(support["edge_groups"],support["interior_groups"])>=6)
    return dict(groups=groups,support=support,identity=ids)


def run(read,audit):
    split = base.load("data/metadata/folio_split.json")
    views = {v:prepare(read(f"results/E1165/v1/{v}/frame.json.gz"),split,audit,v) for v in VIEWS}
    result = dict(outcome="UNASSESSABLE_SUPPORT",views=views,summaries={})
    if not all(r["support"]["passes"] for r in views.values()):
        return result
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i,(v,r) in enumerate(views.items()):
        rows = {g:(x["support"]["informative"],group_scores(x,audit))
                for g,x in r["groups"].items() if x["bins"]}
        summaries[v] = {k:sampler([dict(group=g,glyphs=n,gain_bits=x[k])
                                  for g,(n,x) in rows.items()],1370000+i)["summary"] for k in METRICS}
    outcome = "UNRESOLVED"
    if all(s[k]["mean"]>.02 and s[k]["low"]>0 for s in summaries.values()
           for k in ("edge_base","edge_inner")):
        outcome = "EDGE_WINS"
    elif all(s["inner_base"]["mean"]>.02 and s["inner_base"]["low"]>0
             and s["edge_inner"]["mean"]<-.02 and s["edge_inner"]["high"]<0 for s in summaries.values()):
        outcome = "INNER_WINS"
    result.update(outcome=outcome,summaries=summaries)
    return result


def selfcheck(audit):
    lines = [{"cat","bat","cot"},{"bat","cat"},{"bat","cab"},{"cats","cot"}]
    idx = prior.neighbor_index(set().union(*lines),audit)
    prev = Counter(w for line in lines for w in line)
    assert weights(idx,lines,"cat",audit,prev)==(2,4)
    assert weights(idx,lines,"cot",audit,prev)==(2,0)
    r = group_data(lines,audit)
    assert r["bins"]=={"2/4":[3,2]}
    assert r["support"]["total"]==6 and r["support"]["deterministic"]==3
    s = group_scores(dict(bins={"2/4":[1,1]}),audit)
    assert s["edge_base"]>0>s["inner_base"] and s["excess"]==float(F(1,3))


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed==prior.sources() and len(allowed)==2
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    if preflight:
        print(f"{phase}: exact anchor prevalence, paired orientation and odds fixtures passed")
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
            base.near(result,base.readgz(p),"substitution edge co-occurrence")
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
