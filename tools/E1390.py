"""Compare A+B and B+B pools at identical opening-prediction budgets."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1389 as previous

base, archive, donor = previous.base, previous.archive, previous.previous
OUT = "results/E1390"
REG = "data/metadata/E1390_registration.json"
CLOSURE = "data/metadata/E1389_exposure_and_closure.json"
METRICS = ("shared_b_pool", "shared_own", "b_pool_own", "shared_marginal", "b_pool_marginal",
           "shared_b_pool_q", "shared_b_pool_within_flag")


def sources():
    last = base.load(CLOSURE)
    assert last["closed"] and last["auditor"]["status"] == "AUDIT_PASS"
    return {phase: previous.sources()[phase] | last[phase]["outputs"] for phase in ("producer", "auditor")}


def sample_digest(events):
    ids = sorted(e[:2] for e in events)
    return sha256(json.dumps(ids,separators=(",",":")).encode("ascii")).hexdigest()


def donors(pools, budgets, view, replicate, audit):
    tables, original, extra = {}, {}, {}
    for f,cells in pools.items():
        tables[f], original[str(f)], extra[str(f)] = {}, {}, {}
        for role in donor.ROLES:
            n = budgets[str(f)][role]
            a = donor.select(cells["A",role],n,view,f,replicate,audit)
            both_b = donor.select(cells["B",role],2*n,view,f,replicate,audit)
            b, additional_b = both_b[:n],both_b[n:]
            assert len(b) == len(additional_b) == len(a) == n
            assert {e[:2] for e in b}.isdisjoint(e[:2] for e in additional_b)
            tables[f][role] = (donor.count(a),donor.count(b),donor.count(additional_b))
            original[str(f)].update({"A/"+role:sample_digest(a),"B/"+role:sample_digest(b)})
            extra[str(f)][role] = sample_digest(additional_b)
    return tables,original,extra


def support_for(prepared):
    support,_,_,_,pools = prepared
    capacities = {str(f):{role:len(cells["B",role]) for role in donor.ROLES} for f,cells in pools.items()}
    passes = support["passes"] and all(n >= 2*support["budgets"][f][role]
                                      for f,roles in capacities.items() for role,n in roles.items())
    return support | dict(passes=passes,b_capacities=capacities)


def gains(a,b,extra,left,right,row,col,audit):
    shared,b_pool,own = (previous.calibrate(weights,left,right,audit)
                         for weights in ((a+b)/2+.5,(extra+b)/2+.5,b+.5))
    flag,inside = previous.decompose(shared,b_pool,row,col,previous.GLYPHS["q"])
    sh,bp,o,m = shared[row,col],b_pool[row,col],own[row,col],right[col]
    return (np.log2(sh/bp),np.log2(sh/o),np.log2(bp/o),np.log2(sh/m),np.log2(bp/m),flag,inside)


def evaluate_view(view,prepared,balanced,old,audit,index,budget):
    support = support_for(prepared)
    _,groups,sizes,batches,pools = prepared
    assert old["groups"] == groups and old["group_sizes"] == dict(sizes)
    assert old["metrics"] == list(previous.METRICS)
    all_replicates, new_digests = [], []
    for r,reference in enumerate(balanced["replicates"]):
        budget()
        tables,seals,extra = donors(pools,support["budgets"],view,r,audit)
        assert seals == reference["sample_sha256"]
        totals = np.zeros((len(METRICS),len(groups)))
        for (f,role),(row,col,group,left,right) in batches.items():
            first,second,third = tables[f][role]
            a = previous.matrix(first,"A",role)
            b,c = (previous.matrix(t,"B",role) for t in (second,third))
            assert a.sum() == b.sum() == c.sum() == support["budgets"][str(f)][role]
            for j,values in enumerate(gains(a,b,c,left,right,row,col,audit)):
                totals[j] += np.bincount(group,weights=values,minlength=len(groups))
        archived = np.array(old["replicate_group_sums"][r])
        assert np.allclose(totals[1],-archived[0],rtol=0,atol=1e-9)
        assert np.allclose(totals[3],archived[2],rtol=0,atol=1e-9)
        assert np.allclose(totals[3]-totals[1],archived[1],rtol=0,atol=1e-9)
        assert np.allclose(totals[0],totals[1]-totals[2],rtol=0,atol=1e-9)
        assert np.allclose(totals[0],totals[3]-totals[4],rtol=0,atol=1e-9)
        assert np.allclose(totals[0],totals[5]+totals[6],rtol=0,atol=1e-9)
        all_replicates.append(totals)
        new_digests.append(extra)
    assert len(all_replicates) == donor.REPLICATES
    averaged = np.mean(all_replicates,axis=0)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m:sampler([dict(group=g,glyphs=sizes[g],gain_bits=float(averaged[j,i]))
                 for i,g in enumerate(groups)],1390000+index)["summary"] for j,m in enumerate(METRICS)}
    denominators = np.array([sizes[g] for g in groups])
    points = [float(np.mean(x[0]/denominators)) for x in all_replicates]
    return dict(support=support,summaries=summaries,groups=groups,group_sizes=dict(sizes),metrics=list(METRICS),
                replicate_group_sums=[r.tolist() for r in all_replicates],new_sample_digests=new_digests,
                primary_replicate_range=[min(points),max(points)])


def evaluate(original,balanced,old,audit,budget):
    assert old["outcome"] == "UNRESOLVED" and balanced["outcome"] == "RETAINED"
    prepared = {v:previous.prepare(original["views"][v],balanced["views"][v],audit) for v in base.VIEWS}
    support = {v:support_for(p) for v,p in prepared.items()}
    if not all(s["passes"] for s in support.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views={v:dict(support=s) for v,s in support.items()})
    views = {v:evaluate_view(v,p,balanced["views"][v],old["views"][v],audit,i,budget)
             for i,(v,p) in enumerate(prepared.items())}
    stats = [r["summaries"]["shared_b_pool"] for r in views.values()]
    outcome = "UNRESOLVED"
    if all(s["mean"]>.01 and s["low"]>0 for s in stats):
        outcome = "A_CONTRIBUTES"
    elif all(s["mean"]<-.01 and s["high"]<0 for s in stats):
        outcome = "B_PREFERRED"
    elif all(s["low"]>=-.01 and s["high"]<=.01 for s in stats):
        outcome = "SMALL_POOL_GAP"
    return dict(outcome=outcome,views=views)


def selfcheck(audit):
    n = len(previous.ALPHABET)
    a,b = np.zeros((n,n)),np.zeros((n,n))
    a[0,0] = a[1,1] = b[0,1] = b[1,0] = 8
    target = np.full(n,1/n)
    row,col = np.array([0,1]),np.array([0,1])
    assert np.all(gains(a,b,a,target,target,row,col,audit)[0] == 0)
    assert np.all(gains(a,b,b,target,target,row,col,audit)[0] > 0)
    pools = {0:{(label,role): [(i+offset,1,"g",1,label,role,"o","q") for i in range(size)]
                for label,offset,size in (("A",0,2),("B",10,5)) for role in donor.ROLES}}
    budgets = {"0":dict.fromkeys(donor.ROLES,2)}
    tables,seals,extra = donors(pools,budgets,"ZL_EVA",0,audit)
    assert seals == donor.balanced_tables(pools,budgets,"ZL_EVA",0,audit)[1]
    assert extra["0"]["SECOND"] != seals["0"]["B/SECOND"]
    assert [sum(t.values()) for t in tables[0]["SECOND"]] == [2,2,2]
    assert not support_for((dict(passes=True,budgets={"0":dict.fromkeys(donor.ROLES,3)}),None,None,None,pools))["passes"]


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p)==h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: donor replacement, disjointness and pool contrast fixtures passed")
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

            data = [read(f"results/E{n}/{phase}.json.gz") for n in (1387,1388,1389)]
            result = evaluate(*data,audit,budget)
        budget()
        assert set(consumed) == set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p:base.sha(p)}
            base.near(result,base.readgz(p),"same-size junction pools")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < cap
        base.write(output,result,True)
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       views={v:{k:d[k] for k in ("support","summaries","primary_replicate_range") if k in d}
                              for v,d in result["views"].items()},
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
