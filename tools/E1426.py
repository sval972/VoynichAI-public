"""Test a single Currier odds multiplier against pooled q-count forecasts."""
from collections import Counter, defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1425 as previous

base, archive, inputs = previous.base, previous.archive, previous.inputs
OUT = "results/E1426"
REG = "data/metadata/E1426_registration.json"
CAP = previous.CAP
REFERENCE = "data/metadata/E1425_exposure_and_closure.json"


def tilt(p, multiplier):
    return p*multiplier/(1-p+p*multiplier)


def calibrate(points, q_count, audit):
    with localcontext() as ctx:
        ctx.prec = 45
        if audit:
            weights = [(Decimal(p.numerator)/Decimal(p.denominator), n) for p,n in points.items()]
            half, upper = Decimal(".5"), Decimal(1)
        else:
            weights = list(points.items())
            half, upper = .5, 1.
        weights.append((half,2))
        target = q_count+1

        def predicted(m):
            return sum(n*tilt(p,m) for p,n in weights)

        while predicted(upper) < target:
            upper *= 2
            assert upper <= 2**32
        lower = upper*0
        for _ in range(60):
            mid = (lower+upper)/2
            if predicted(mid) < target:
                lower = mid
            else:
                upper = mid
        result = round((lower+upper)/2,12)
        assert abs(predicted(result)-target) <= max(1,sum(n for _,n in weights))*1e-10
        return Fraction(result) if audit else result


def fit(events, audit):
    tables = previous.fitting(events,audit)
    multipliers = {}
    for fold,table in tables.items():
        points = defaultdict(Counter)
        positives = Counter()
        for r,_,cell,_,q in events:
            if r["fold"] != fold:
                label = r["label"]
                p,_ = previous.marginal(table,cell,label,audit)
                points[label][p] += 1
                positives[label] += q
        assert all(points[l] for l in ("A","B"))
        multipliers[fold] = {l:calibrate(points[l],positives[l],audit) for l in ("A","B")}
    return tables,multipliers


def prepare(frame, geom, annotation, audit):
    data,sides = previous.prepare(frame,geom,annotation,audit)
    labels = {r["source_index"]:r["label"] for r in data["records"]}
    _,events = previous.baseline.prepare(frame)
    for r, *_ in events:
        r["label"] = labels[r["source_index"]]
    events = [e for e in events if e[0]["label"] is not None]
    tables,multipliers = fit(events,audit)
    by_line = defaultdict(list)
    for r,_,cell,_,q in events:
        fold,label = r["fold"],r["label"]
        b,_ = previous.marginal(tables[fold],cell,label,audit)
        by_line[r["source_index"]].append((tilt(b,multipliers[fold][label]),q))
    adjusted = {}
    for sid,label in labels.items():
        if label is not None:
            slots = by_line[sid]
            adjusted[sid] = previous.geometry.likelihoods([p for p,_ in slots],sum(q for _,q in slots),audit)
    active_groups = set()
    active_sides = 0
    for (group,_),runs in sides.items():
        for i,(ids,pairs) in enumerate(runs):
            runs[i] = (ids,[pairs[0],previous.run_conditional([adjusted[j] for j in ids])])
        informative = [sum(abs(p[j][0]-p[j][1]) > max(p[j])*1e-12 for _,p in runs) for j in (0,1)]
        if min(informative) >= 2:
            active_sides += 1
            active_groups.add(group)
    data["support"].update(informative_sides=active_sides,informative_groups=len(active_groups),
                           passes=active_sides >= 25 and len(active_groups) >= 15)
    data["multipliers"] = {str(f):{l:float(m) for l,m in d.items()} for f,d in multipliers.items()}
    return data,sides


def evaluate(read,phase,audit):
    geom = read(f"results/E1420/{phase}.json.gz")
    annotation = read(f"results/E1401/{phase}.json.gz")
    reference = base.load(REFERENCE)
    assert reference["closed"] and reference["auditor"]["status"] == "AUDIT_PASS"
    assert geom["outcome"] == "PERSIST_GAIN" and annotation["outcome"] == "UNRESOLVED"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(inputs.corpus.frame_path(v))
        base.validate_frame(frame,split,folds,base.ALPHABET)
        prepared[v] = prepare(frame,geom["views"][v],annotation["views"][v],audit)
    if not all(d["support"]["passes"] for d,_ in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views={v:d for v,(d,_) in prepared.items()})
    views = {v:previous.score(d,s,audit,1426000+i) for i,(v,(d,s)) in enumerate(prepared.items())}
    for v,d in views.items():
        old = reference["auditor"]["views"][v]
        assert d["support"]["additional_runs"] == old["support"]["additional_runs"]
        assert abs(d["summaries"]["pooled_side"]["mean"]-old["summaries"]["pooled_side"]["mean"]) < 1e-10
    stats = [d["summaries"] for d in views.values()]

    def passes(metric):
        return all(s[metric]["mean"] > .01 and s[metric]["low"] > 0 for s in stats)

    qualified = passes("aware_run")
    attenuated = qualified and passes("attenuation")
    residual = "UNRESOLVED"
    if passes("aware_side"):
        residual = "SIDE_GAIN"
    elif all(s["aware_side"]["low"] >= -.01 and s["aware_side"]["high"] <= .01 for s in stats):
        residual = "SMALL_GAP"
    return dict(outcome="ATTENUATED" if attenuated else "QUALIFIED_UNRESOLVED" if qualified else "UNQUALIFIED",
                residual=residual,views=views)


def selfcheck(audit):
    p = Fraction(1,2) if audit else .5
    assert abs(calibrate(Counter({p:6}),3,audit)-1) < 1e-12
    m = calibrate(Counter({p:6}),5,audit)
    assert abs(float(m)-3) < 1e-12 and abs(float(tilt(p,m))-.75) < 1e-12
    cell = ("y",4,False)
    rows = [(dict(label=l,fold=f),3,cell,(False,False),q)
            for l,f,q in (("A",0,True),("A",1,False),("B",1,True),("B",0,False))]
    table,params = fit(rows,audit)
    assert table[0][0][cell] == 2 and params[0]["A"] < 1 < params[0]["B"]
    owned = dict(multipliers={"0":{"A":float(params[0]["A"])}},gains=[0.,1.])
    assert json.loads(json.dumps(owned)) == owned


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == previous.sources()[phase] and all(base.sha(p) == h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: odds calibration, fold isolation and JSON round trip verified")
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
            base.near(result,base.readgz(p),"Currier odds calibration")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output,result,True)
        summaries = {v:{k:d[k] for k in ("support","summaries","multipliers") if k in d} for v,d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       residual=result.get("residual"),views=summaries,outputs={output:base.sha(output)},
                       sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']} residual={receipt['residual']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
