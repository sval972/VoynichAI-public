"""Predict literal opening glyphs with fixed receiving marginals."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1388 as previous

base, archive = previous.base, previous.archive
OUT = "results/E1389"
REG = "data/metadata/E1389_registration.json"
CLOSURE = "data/metadata/E1388_exposure_and_closure.json"
METRICS = ("own_shared", "own_marginal", "shared_marginal", "other_marginal", "own_shared_q", "own_shared_within_flag")
ALPHABET = tuple(base.ALPHABET)
GLYPHS = {x:i for i,x in enumerate(ALPHABET)}


def sources():
    last = base.load(CLOSURE)
    assert last["closed"] and last["auditor"]["status"] == "AUDIT_PASS" and last["auditor"]["outcome"] == "RETAINED"
    return {phase: previous.sources()[phase] | last[phase]["outputs"] for phase in ("producer", "auditor")}


def calibrate(weights, left, right, audit):
    """Positive row conditionals with specified joint margins and seed odds."""
    if audit:
        col_weights = np.ones(len(right))
        for _ in range(2000):
            raw = weights * col_weights
            conditional = raw / raw.sum(axis=1)[:,None]
            observed = left @ conditional
            if np.max(np.abs(observed/right-1)) <= 1e-11:
                break
            col_weights *= right/observed
        else:
            raise ArithmeticError("column fit did not converge")
        joint = left[:,None]*conditional
    else:
        joint = weights.copy()
        for _ in range(2000):
            joint *= right / joint.sum(axis=0)
            joint *= (left / joint.sum(axis=1))[:,None]
            if np.max(np.abs(joint.sum(axis=0)/right-1)) <= 1e-11:
                break
        else:
            raise ArithmeticError("joint fit did not converge")
        conditional = joint/left[:,None]
    assert np.all(conditional > 0) and np.max(np.abs(conditional.sum(axis=1)-1)) < 1e-12
    assert np.max(np.abs(joint.sum(axis=0)/right-1)) <= 1.01e-11
    assert np.max(np.abs(joint.sum(axis=1)/left-1)) < 1e-12
    scaling = np.log(joint/weights)
    assert np.max(np.abs(scaling-scaling[:,:1]-scaling[:1,:]+scaling[0,0])) < 1e-9
    return conditional


def matrix(table,label,role):
    return np.array([[table[label,role,a,b] for b in ALPHABET] for a in ALPHABET],dtype=float)


def prepare(original, balanced, audit):
    support,_,pools,full = previous.prepare(original,audit)
    assert balanced["support"] == support
    events = sorted(e for e in previous.inventory(original) if e[4] == "B")
    groups = sorted({e[2] for e in events})
    folds = sorted({e[3] for e in events})
    sizes = Counter(e[2] for e in events)
    group_ids = {g:i for i,g in enumerate(groups)}
    batches = {}
    for f in folds:
        for role in previous.ROLES:
            here = [e for e in events if e[3] == f and e[5] == role]
            row, col, group = (np.array([values(e) for e in here],dtype=int) for values in
                               (lambda e: GLYPHS[e[6]], lambda e: GLYPHS[e[7]], lambda e: group_ids[e[2]]))
            table = matrix(full[f],"B",role)
            left, right = table.sum(axis=1)+.5, table.sum(axis=0)+.5
            batches[f,role] = (row,col,group,left/left.sum(),right/right.sum())
    assert sum(len(b[0]) for b in batches.values()) == len(events)
    info = dict(events=len(events),groups=len(groups),folds=folds,budgets=support["budgets"],
                passes=folds == list(range(5)) and len(events) >= 1000 and len(groups) >= 10 and support["passes"])
    return info,groups,sizes,batches,pools


def decompose(own, shared, row, col, q):
    own_q, shared_q = own[row,q], shared[row,q]
    a = np.where(col==q,own_q,1-own_q)
    b = np.where(col==q,shared_q,1-shared_q)
    flag = np.log2(a/b)
    inside = np.log2((own[row,col]/a)/(shared[row,col]/b))
    assert np.allclose(flag+inside,np.log2(own[row,col]/shared[row,col]),rtol=0,atol=1e-12)
    return flag,inside


def evaluate_view(view, prepared, balanced, audit, index):
    support,groups,sizes,batches,pools = prepared
    replicates, fit_input_digests = [], []
    q = GLYPHS["q"]
    for r,record in enumerate(balanced["replicates"]):
        counts,seals = previous.balanced_tables(pools,support["budgets"],view,r,audit)
        assert seals == record["sample_sha256"]
        totals = np.zeros((len(METRICS),len(groups)))
        fit_input = []
        for (f,role),(row,col,group,left,right) in batches.items():
            a,b = (matrix(counts[f],label,role) for label in previous.prior.LABELS)
            assert a.sum() == b.sum() == support["budgets"][str(f)][role]
            fit_input.append([f,role,a.tolist(),b.tolist(),left.tolist(),right.tolist()])
            own, shared, other = (calibrate(w,left,right,audit) for w in (b+.5,(a+b)/2+.5,a+.5))
            flag,inside = decompose(own,shared,row,col,q)
            own_obs, shared_obs, other_obs, marginal = own[row,col],shared[row,col],other[row,col],right[col]
            metrics = (np.log2(own_obs/shared_obs),np.log2(own_obs/marginal),np.log2(shared_obs/marginal),
                       np.log2(other_obs/marginal),flag,inside)
            for j,values in enumerate(metrics):
                totals[j] += np.bincount(group,weights=values,minlength=len(groups))
        assert np.allclose(totals[0],totals[4]+totals[5],rtol=0,atol=1e-9)
        assert np.allclose(totals[1],totals[0]+totals[2],rtol=0,atol=1e-9)
        replicates.append(totals)
        fit_input_digests.append(sha256(json.dumps(fit_input,separators=(",",":")).encode("ascii")).hexdigest())
    assert len(replicates) == previous.REPLICATES
    averaged = np.mean(replicates,axis=0)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m:sampler([dict(group=g,glyphs=sizes[g],gain_bits=float(averaged[j,i]))
                 for i,g in enumerate(groups)],1389000+index)["summary"] for j,m in enumerate(METRICS)}
    return dict(support=support,summaries=summaries,group_sizes=dict(sizes),groups=groups,
                metrics=list(METRICS),replicate_group_sums=[r.tolist() for r in replicates],
                fit_input_digests=fit_input_digests)


def evaluate(original,balanced,audit):
    assert original["decisions"]["cohort_premium"]["B"] and balanced["outcome"] == "RETAINED"
    prepared = {v:prepare(original["views"][v],balanced["views"][v],audit) for v in base.VIEWS}
    if not all(p[0]["passes"] for p in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views={v:dict(support=p[0]) for v,p in prepared.items()})
    views = {v:evaluate_view(v,p,balanced["views"][v],audit,i) for i,(v,p) in enumerate(prepared.items())}
    all_scores = [v["summaries"] for v in views.values()]

    def positive(*metrics):
        return all(s[m]["mean"]>.01 and s[m]["low"]>0 for s in all_scores for m in metrics)

    own_shared = [s["own_shared"] for s in all_scores]
    outcome = "UNRESOLVED"
    if positive("own_shared","own_marginal"):
        outcome = "OWN_ADVANTAGE"
    elif positive("shared_marginal"):
        if all(s["low"]>=-.01 and s["high"]<=.01 for s in own_shared):
            outcome = "SHARED_SUFFICIENT"
        elif all(s["mean"]<-.01 and s["high"]<0 for s in own_shared):
            outcome = "SHARED_ADVANTAGE"
    return dict(outcome=outcome,views=views)


def selfcheck(audit):
    weights = np.array([[8.,2.,1.],[3.,4.,6.]])
    left, right = np.array([.2,.8]),np.array([.3,.5,.2])
    fitted = calibrate(weights,left,right,audit)
    rescaled = weights * np.array([5.,.1])[:,None] * np.array([.3,13.,7.])
    assert np.allclose(fitted,calibrate(rescaled,left,right,audit),rtol=0,atol=1e-10)
    assert np.allclose(fitted,calibrate(weights,left,right,not audit),rtol=0,atol=1e-10)
    independent = calibrate(np.ones((2,3)),left,right,audit)
    assert np.allclose(independent,right,rtol=0,atol=1e-12)
    r,c = np.array([0,1]),np.array([0,2])
    flag, inside = decompose(fitted,independent,r,c,0)
    assert abs(inside[0]) < 1e-12 and np.allclose(flag+inside,np.log2(fitted[r,c]/right[c]),rtol=0,atol=1e-12)


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p)==h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: common margins, odds preservation and q decomposition passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start, consumed = time.monotonic(), []
    cap = 4*1024**2
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed
                journal.write(json.dumps(dict(path=path,digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path,allowed[path],cap=cap))

            result = evaluate(read(f"results/E1387/{phase}.json.gz"),read(f"results/E1388/{phase}.json.gz"),audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p:base.sha(p)}
            base.near(result,base.readgz(p),"opening prediction at common margins")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < cap
        base.write(output,result,True)
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       views={v:{k:d[k] for k in ("support","summaries") if k in d} for v,d in result["views"].items()},
                       outputs={output:base.sha(output)}, sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
