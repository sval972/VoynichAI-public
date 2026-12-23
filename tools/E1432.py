"""Test separate left and right gallows-context evidence."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1431 as prior

base, archive = prior.base, prior.archive
OUT = "results/E1432"
REG = "data/metadata/E1432_registration.json"
CAP = prior.CAP
METRICS = (*prior.METRICS,"cross_minus_joint")


def sources():
    seal = base.load("data/metadata/E1431_exposure_and_closure.json")
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {p:prior.inputs.sources() | seal[p]["outputs"] for p in ("producer","auditor")}


def separate(donor):
    tables = [defaultdict(Counter),defaultdict(Counter)]
    for (left,right),counts in donor["cells"].items():
        tables[0][left].update(counts)
        tables[1][right].update(counts)
    for table in tables:
        assert sum(sum(d.values()) for d in table.values()) == donor["n"]
    return tables


def probabilities(target,donor,tables,cell):
    left,right = [t.get(c,{}) for t,c in zip(tables,cell,strict=True)]
    weights = [m*((left.get(g,0)+8*p)/p)*((right.get(g,0)+8*p)/p)
               for g,m,p in zip(prior.GLYPHS,target,donor["donor"],strict=True)]
    total = sum(weights)
    return [w/total for w in weights]


def prepare(frame,view,old,audit):
    data,events = prior.prepare(frame,view,audit)
    fitted = prior.fits(events,audit)
    support = prior.readiness(events,fitted)
    assert support == old["support"]
    assert data["excluded_lines"] == old["excluded_lines"]
    matched = {str(f):{r:table["plain",r]["n"] for r in prior.ROLES} for f,table in fitted.items()}
    assert matched == old["matched_fit_counts"]
    frozen = {r["source_index"]:r for r in old["records"]}
    assert len(frozen) == len(data["records"])
    for r in data["records"]:
        assert r == {k:v for k,v in frozen[r["source_index"]].items() if k != "scores"}
    return data | dict(support=support,matched_fit_counts=matched),events,fitted,frozen


def score(data,events,fitted,frozen,audit,seed):
    sides = {f:{k:separate(d) for k,d in t.items()} for f,t in fitted.items()}
    groups = {f:defaultdict(list) for f in prior.FORMS}
    reference = {}
    for r in frozen.values():
        for w,i,*values in r.get("scores",[]):
            reference[r["source_index"],w,i] = values
    assert len(reference) == len(events)
    for r,w,i,form,role,cell,g,_ in events:
        other = prior.FORMS[1-prior.FORMS.index(form)]
        fold = r["fold"]
        fit = fitted[fold]
        table = sides[fold]
        target = fit[form,role]["target"]
        index = prior.GLYPHS.index(g)
        b = target[index]
        old_own = prior.probabilities(target,fit[form,role],cell)[index]
        old_cross = prior.probabilities(target,fit[other,role],cell)[index]

        def delta(a,b):
            return prior.inputs.log_ratio(a,b,audit)

        old = [delta(old_cross,b),delta(old_own,b),delta(old_own,old_cross)]
        base.near(old,reference[r["source_index"],w,i],"original joint-context score")
        own = probabilities(target,fit[form,role],table[form,role],cell)[index]
        cross = probabilities(target,fit[other,role],table[other,role],cell)[index]
        gains = [delta(cross,b),delta(own,b),delta(own,cross),delta(cross,old_cross)]
        r.setdefault("scores",[]).append([w,i,*gains])
        groups[form][r["group"]].append(gains)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for j,form in enumerate(prior.FORMS):
        summaries[form] = {m:sampler([dict(group=g,glyphs=len(rows),gain_bits=prior.common.group_total([v[i] for v in rows]))
                                      for g,rows in sorted(groups[form].items())],seed+j)["summary"]
                           for i,m in enumerate(METRICS)}
    return data | dict(summaries=summaries)


def evaluate(read,phase,audit):
    old = read(f"results/E1431/{phase}.json.gz")
    assert old["outcome"] == "UNRESOLVED"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(prior.inputs.corpus.frame_path(v))
        base.validate_frame(frame,split,folds,base.ALPHABET)
        prepared[v] = prepare(frame,v,old["views"][v],audit)
    if not all(p[0]["support"]["passes"] for p in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views={v:p[0] for v,p in prepared.items()})
    views = {v:score(*p,audit,1432000+2*i) for i,(v,p) in enumerate(prepared.items())}
    flags = prior.decision([s for d in views.values() for s in d["summaries"].values()])
    outcome = "TRANSFER_AND_FORM_SPECIFIC" if all(flags.values()) else (
        "TRANSFER_GAIN" if flags["transfer"] else "FORM_SPECIFIC" if flags["form_specific"] else "UNRESOLVED")
    return dict(outcome=outcome,decisions=flags,views=views)


def selfcheck(audit):
    target = prior.marginal(Counter({"f":1,"k":2}),audit)
    counts = {("a","b"):Counter({"f":2}),("a","c"):Counter({"k":1}),("d","b"):Counter({"p":2})}
    donor = dict(cells=counts,n=5,donor=prior.marginal(sum(counts.values(),Counter()),audit))
    tables = separate(donor)
    assert tables[0]["a"] == {"f":2,"k":1} and tables[1]["b"] == {"f":2,"p":2}
    assert abs(float(sum(probabilities(target,donor,tables,("a","b"))))-1) < 1e-12
    for x,y in zip(target,probabilities(target,donor,tables,("x","y")),strict=True):
        assert abs(float(x-y)) < 1e-12
    left_only = probabilities(target,donor,tables,("a","y"))
    reference = prior.probabilities(target,donor | dict(cells={("a","y"):tables[0]["a"]}),("a","y"))
    assert all(abs(float(a-b)) < 1e-12 for a,b in zip(left_only,reference,strict=True))


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: factorized counts, normalization and unseen-context fallback verified")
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
            base.near(result,base.readgz(p),"separable gallows context")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output,result,True)
        summaries = {v:{k:d[k] for k in ("support","summaries","excluded_lines") if k in d} for v,d in result["views"].items()}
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
