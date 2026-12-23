"""Attribute the gallows transfer loss to individual contextual cues."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1432 as combined

prior, base, archive = combined.prior, combined.base, combined.archive
OUT = "results/E1433"
REG = "data/metadata/E1433_registration.json"
CAP = combined.CAP
METRICS = ("left_marginal","right_marginal","left_right","both_left","both_right")


def sources():
    seal = base.load("data/metadata/E1432_exposure_and_closure.json")
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {p:prior.inputs.sources() | seal[p]["outputs"] for p in ("producer","auditor")}


def flank(target,donor,table,unit):
    c = table.get(unit,{})
    weights = [m*(c.get(g,0)+8*p)/p for g,m,p in zip(prior.GLYPHS,target,donor["donor"],strict=True)]
    total = sum(weights)
    return [w/total for w in weights]


def score(data,events,fitted,frozen,audit,seed):
    separate = {f:{k:combined.separate(d) for k,d in t.items()} for f,t in fitted.items()}
    previous = {(r["source_index"],w,i):gains for r in frozen.values() for w,i,*gains in r.get("scores",[])}
    assert len(previous) == len(events)
    groups = {f:defaultdict(list) for f in prior.FORMS}
    for r,w,i,form,role,cell,g,_ in events:
        other = prior.FORMS[1-prior.FORMS.index(form)]
        fold = r["fold"]
        fit = fitted[fold]
        sides = separate[fold]
        target,donor = fit[form,role]["target"],fit[other,role]
        j = prior.GLYPHS.index(g)
        b = target[j]
        joint = prior.probabilities(target,donor,cell)[j]
        both = combined.probabilities(target,donor,sides[other,role],cell)[j]
        own = combined.probabilities(target,fit[form,role],sides[form,role],cell)[j]

        def ratio(a,b):
            return prior.inputs.log_ratio(a,b,audit)

        old = [ratio(both,b),ratio(own,b),ratio(own,both),ratio(both,joint)]
        base.near(old,previous[r["source_index"],w,i],"original factorized scores")
        left,right = [flank(target,donor,t,u)[j] for t,u in zip(sides[other,role],cell,strict=True)]
        gains = [ratio(left,b),ratio(right,b),ratio(left,right),ratio(both,left),ratio(both,right)]
        assert abs(gains[2]-gains[0]+gains[1]) < 1e-12
        r.setdefault("scores",[]).append([w,i,*gains])
        groups[form][r["group"]].append(gains)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for j,form in enumerate(prior.FORMS):
        summaries[form] = {m:sampler([dict(group=g,glyphs=len(rows),gain_bits=prior.common.group_total([v[i] for v in rows]))
                                      for g,rows in sorted(groups[form].items())],seed+j)["summary"]
                           for i,m in enumerate(METRICS)}
    return data | dict(summaries=summaries)


def decision(stats):
    def lower(m):
        return all(s[m]["mean"] < -.01 and s[m]["high"] < 0 for s in stats)
    flags = []
    if lower("left_right") and lower("left_marginal"):
        flags.append("LEFT_MORE_HARMFUL")
    if all(s["left_right"]["mean"] > .01 and s["left_right"]["low"] > 0 for s in stats) and lower("right_marginal"):
        flags.append("RIGHT_MORE_HARMFUL")
    if lower("both_left") and lower("both_right"):
        flags.append("COMBINATION_MORE_HARMFUL")
    return flags or ["UNRESOLVED"]


def evaluate(read,phase,audit):
    old = read(f"results/E1432/{phase}.json.gz")
    assert old["outcome"] == "UNRESOLVED"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(prior.inputs.corpus.frame_path(v))
        base.validate_frame(frame,split,folds,base.ALPHABET)
        prepared[v] = combined.prepare(frame,v,old["views"][v],audit)
    if not all(p[0]["support"]["passes"] for p in prepared.values()):
        return dict(outcome=["UNASSESSABLE_SUPPORT"],views={v:p[0] for v,p in prepared.items()})
    views = {v:score(*p,audit,1433000+2*i) for i,(v,p) in enumerate(prepared.items())}
    return dict(outcome=decision([s for d in views.values() for s in d["summaries"].values()]),views=views)


def selfcheck(audit):
    target = prior.marginal(Counter({"f":1,"k":2}),audit)
    counts = {("a","b"):Counter({"f":2}),("a","c"):Counter({"k":1})}
    donor = dict(cells=counts,n=3,donor=prior.marginal(sum(counts.values(),Counter()),audit))
    left,right = combined.separate(donor)
    for table,u in ((left,"a"),(right,"b")):
        assert abs(float(sum(flank(target,donor,table,u)))-1) < 1e-12
        assert all(abs(float(a-b)) < 1e-12 for a,b in zip(flank(target,donor,table,"x"),target,strict=True))
    assert all(abs(float(a-b)) < 1e-12 for a,b in zip(flank(target,donor,left,"a"),
                   combined.probabilities(target,donor,[left,right],("a","x")),strict=True))
    row = dict(outcome=["UNRESOLVED"],gains=[[0.,1.]])
    assert json.loads(json.dumps(row)) == row


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: single-neighbor normalization, fallback and output shape verified")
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
            base.near(result,base.readgz(p),"gallows single-neighbor attribution")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output,result,True)
        summaries = {v:{k:d[k] for k in ("support","summaries") if k in d} for v,d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],views=summaries,
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
