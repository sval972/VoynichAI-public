"""Measure neighboring word lengths at fixed early and late line inventories."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import permutations
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as base, E1194 as archive, E1361 as distances

OUT = "results/E1397"
REG = "data/metadata/E1397_registration.json"
REPRESENTATIONS = ("literal","grouped")
METRICS = ("whole","position","half")


def halves(lengths):
    interior = lengths[2:-1]
    n = len(interior)//2
    return interior[:n],interior[n:]


def components(parts,audit):
    interior = parts[0]+parts[1]
    edges = sum(max(len(ns)-1,0) for ns in parts)
    actual,half = 0,F()
    for ns in parts:
        if len(ns)>=2:
            n,e = distances.distances(ns,audit)
            actual += n
            half += e
    whole = distances.distances(interior,audit)[1]*edges/(len(interior)-1) if edges else F()
    assert whole-actual == (whole-half)+(half-actual)
    return edges,actual,whole,half


def prepare(frame,rep,audit):
    lines, eligible = [],[]
    variable_groups = set()
    variable_edges = 0
    for r in frame:
        words = r["line"].split(" ")
        identity = {k:r[k] for k in ("source_index","locus","group","page","fold")}
        if rep=="grouped":
            units = [base.segment(w,audit) for w in words]
            unsupported = [i for i,w in enumerate(units) if w is None]
            if unsupported:
                lines.append(identity | dict(unsupported=unsupported))
                continue
            lengths = list(map(len,units))
        else:
            lengths = list(map(len,words))
        part = halves(lengths)
        row = identity | dict(lengths=lengths,half_sizes=list(map(len,part)))
        lines.append(row)
        eligible.append((row,part))
        variable = sum(len(ns)-1 for ns in part if len(ns)>=3 and len(set(ns))>1)
        if variable:
            variable_edges += variable
            variable_groups.add(r["group"])
    info = dict(lines=len(lines),eligible=len(eligible),variable_edges=variable_edges,variable_groups=len(variable_groups),
                passes=variable_edges>=120 and len(variable_groups)>=15)
    return dict(lines=lines,support=info),eligible


def score(prepared,audit,seed):
    record,eligible = prepared
    groups = defaultdict(lambda:[0,F(),F(),F()])
    for row,parts in eligible:
        edges,actual,whole,half = components(parts,audit)
        row.update(edges=edges,actual=actual,whole=str(whole),half=str(half))
        if edges:
            t = groups[row["group"]]
            for j,x in enumerate((edges,whole-actual,whole-half,half-actual)):
                t[j] += x
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m:sampler([dict(group=g,glyphs=t[0],gain_bits=float(t[i])) for g,t in sorted(groups.items())],seed)["summary"]
                 for i,m in enumerate(METRICS,1)}
    assert abs(summaries["whole"]["mean"]-summaries["position"]["mean"]-summaries["half"]["mean"])<1e-12
    return record | dict(summaries=summaries,scored_edges=sum(t[0] for t in groups.values()),scored_groups=len(groups),
                         groups={g:[t[0],*(str(x) for x in t[1:])] for g,t in groups.items()})


def decision(stats):
    if all(s["mean"]>.15 and s["low"]>0 for s in stats):
        return "SMOOTHING"
    if all(s["mean"]<-.15 and s["high"]<0 for s in stats):
        return "ALTERNATION"
    if all(s["low"]>=-.15 and s["high"]<=.15 for s in stats):
        return "SMALL_RESIDUAL"
    return "UNRESOLVED"


def evaluate(read,audit):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(f"results/E1165/v1/{v}/frame.json.gz")
        base.validate_frame(frame,split,folds,base.ALPHABET)
        prepared[v] = {rep:prepare(frame,rep,audit) for rep in REPRESENTATIONS}
    if not all(p[0]["support"]["passes"] for d in prepared.values() for p in d.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views={v:{r:p[0] for r,p in d.items()} for v,d in prepared.items()},decisions={})
    views = {v:{rep:score(d[rep],audit,1397000+i+2*j) for j,rep in enumerate(REPRESENTATIONS)}
             for i,(v,d) in enumerate(prepared.items())}
    decisions = {rep:decision([d[rep]["summaries"]["half"] for d in views.values()]) for rep in REPRESENTATIONS}
    return dict(outcome=decisions["literal"],views=views,decisions=decisions)


def selfcheck(audit):
    assert halves([9,9,1,1,5,3,8,9])==([1,1],[5,3,8])
    assert components(([],[3]),audit)==(0,0,F(),F())
    assert components(([1,4],[]),audit)==(1,3,F(3),F(3))
    a,b = [1,1,4],[2,5,2]
    samples = [sum(abs(x-y) for ns in (left,right) for x,y in zip(ns,ns[1:]))
               for left in permutations(a) for right in permutations(b)]
    assert components((a,b),audit)[3]==F(sum(samples),len(samples))


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed==base.SOURCES and all(base.sha(p)==h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: fixed halves, invariants and labeled permutation expectations passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start,consumed = time.monotonic(),[]
    cap = 4*1024**2
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start<90
                journal.write(json.dumps(dict(path=path,digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path,allowed[path],cap=cap))

            result = evaluate(read,audit)
        assert set(consumed)==set(allowed) and time.monotonic()-start<90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"word length order")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<cap
        base.write(output,result,True)
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],decisions=result["decisions"],
                       views={v:{rep:{k:d[k] for k in ("support","summaries","scored_edges","scored_groups") if k in d}
                                 for rep,d in reps.items()} for v,reps in result["views"].items()},
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
