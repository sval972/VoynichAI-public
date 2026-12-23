"""Compare neighboring glyph-length effects on the same TRAIN run graph."""
from collections import defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1361 as prior

base = prior.base
OUT = "results/E1362"
REG = "data/metadata/E1362_registration.json"
CLOSURE = "data/metadata/E1361_exposure_and_closure.json"


def sources():
    closure = base.load(CLOSURE)
    assert closure["closed"] and closure["auditor"]["status"]=="AUDIT_PASS"
    return {phase:closure[phase]["outputs"] for phase in ("producer","auditor")}


def mean(values):
    values = list(values)
    return sum(values,Fraction())/len(values)


def common_runs(zl,it,audit):
    zl_edges = {(a,b) for run in zl for a,b in zip(run,run[1:])}
    following = {a:b for run in it for a,b in zip(run,run[1:])}
    runs = []
    if audit:
        for run in zl:
            piece = [run[0]]
            for a,b in zip(run,run[1:]):
                if following.get(a)!=b:
                    if len(piece)>1:
                        runs.append(piece)
                    piece = []
                piece.append(b)
            if len(piece)>1:
                runs.append(piece)
    else:
        shared = {a:b for run in zl for a,b in zip(run,run[1:]) if following.get(a)==b}
        for root in sorted(set(shared)-set(shared.values())):
            run = [root]
            while run[-1] in shared:
                run.append(shared[run[-1]])
            runs.append(run)
    assert {(a,b) for run in runs for a,b in zip(run,run[1:])}=={
        (a,b) for a,b in zl_edges if following.get(a)==b}
    return sorted(runs)


def unpack(view,audit):
    paths,identities,values = {},{},{}
    for g,records in view["ledger"].items():
        paths[g] = []
        total = Fraction()
        for row in records:
            loci,lengths,indices = row["loci"],row["lengths"],row["source_indices"]
            assert len(loci)==len(lengths)==len(indices)>0
            assert all(locus not in identities for locus in loci)
            for locus,n,i in zip(loci,lengths,indices):
                identities[locus] = g
                values[locus] = (n,i)
            obs,exp = prior.distances(lengths,audit)
            assert obs==row["observed"] and exp==Fraction(row["expected"])
            total += exp-obs
            paths[g].append(loci)
        links = sum(len(p)-1 for p in paths[g])
        assert links==view["links"][g]
        if links:
            original = next(r for r in view["groups"] if r["group"]==g)
            assert original["links"]==links and abs(original["difference_sum"]-float(total))<1e-10
    assert len({i for _,i in values.values()})==len(values)==view["support"]["lines"]
    assert len(paths)==view["support"]["groups"]
    assert sum(view["links"].values())==view["support"]["links"]
    return paths,identities,values


def evaluate(data,audit):
    z,i = ("ZL_EVA","IT_EVA")
    views = data["views"]
    chains,identities,values = {},{},{}
    for v in (z,i):
        chains[v],identities[v],values[v] = unpack(views[v],audit)
    shared_loci = set(identities[z]) & set(identities[i])
    assert all(identities[z][locus]==identities[i][locus] for locus in shared_loci)
    ledger,group_edges,mobile_edges = {},{},{}
    for g in sorted(set(chains[z]) & set(chains[i])):
        runs = common_runs(chains[z][g],chains[i][g],audit)
        if not runs:
            continue
        ledger[g] = [dict(loci=p,views={v:dict(lengths=[values[v][l][0] for l in p],
                          source_indices=[values[v][l][1] for l in p]) for v in (z,i)}) for p in runs]
        group_edges[g] = sum(len(p)-1 for p in runs)
        mobile_edges[g] = sum(len(r["loci"])-1 for r in ledger[g] if len(r["loci"])>=3
                              and all(len(set(v["lengths"]))>1 for v in r["views"].values()))
    support = dict(shared_loci=len(shared_loci),groups=len(ledger),edges=sum(group_edges.values()),
                   mobile_edges=sum(mobile_edges.values()),mobile_groups=sum(n>0 for n in mobile_edges.values()),
                   runs=sum(map(len,ledger.values())))
    result = dict(outcome="UNASSESSABLE_SUPPORT",support=support,ledger=ledger)
    if not (support["edges"]>=100 and support["groups"]>=15
            and support["mobile_edges"]>=40 and support["mobile_groups"]>=10):
        return result
    groups = {}
    for g,paths in ledger.items():
        totals = {}
        for v in (z,i):
            total = Fraction()
            for r in paths:
                vals = r["views"][v]
                obs,exp = prior.distances(vals["lengths"],audit)
                vals.update(observed=obs,expected=str(exp))
                total += exp-obs
            totals[v] = total
        groups[g] = totals | {"gap":totals[i]-totals[z]}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {key:sampler([dict(group=g,glyphs=group_edges[g],gain_bits=float(totals[key]))
                              for g,totals in groups.items()],1362000)["summary"] for key in (z,i,"gap")}
    full = {v:mean((Fraction(r["expected"])-r["observed"])/r["links"]
                   for r in views[v]["groups"]) for v in (z,i)}
    common = {v:mean(t[v]/group_edges[g] for g,t in groups.items()) for v in (z,i)}
    coverage = {v:full[v]-common[v] for v in (z,i)}
    gap = common[i]-common[z]
    assert full[i]-full[z]==gap+coverage[i]-coverage[z]
    for v in (z,i):
        assert abs(float(full[v])-data["summaries"][v]["mean"])<1e-10
        assert abs(float(common[v])-summaries[v]["mean"])<1e-10
    assert abs(float(gap)-summaries["gap"]["mean"])<1e-10
    s = summaries["gap"]
    outcome = "UNRESOLVED"
    if s["mean"]>.5 and s["low"]>0:
        outcome = "PERSISTS_IT"
    elif s["mean"]<-.5 and s["high"]<0:
        outcome = "REVERSES_ZL"
    elif s["low"]>=-.5 and s["high"]<=.5:
        outcome = "SMALL_COMMON_GAP"
    result.update(outcome=outcome,summaries=summaries,
                  accounting={k:{v:str(x) for v,x in row.items()}
                              for k,row in (("full",full),("common",common),("full_minus_common",coverage))},
                  common_gap=str(gap))
    return result


def selfcheck(audit):
    assert common_runs([["a","b","c","d","e"]],[["a","b"],["c","d","e"]],audit)==[
        ["a","b"],["c","d","e"]]
    assert common_runs([["a","b","c"]],[["a"],["c","b"]],audit)==[]
    def invented(lengths):
        obs,exp = prior.distances(lengths,audit)
        delta = float(exp-obs)
        ledger,links,groups = {},{},[]
        for i in range(20):
            g = str(i)
            ledger[g] = [dict(loci=[f"{g}.{j}" for j in range(6)],lengths=lengths,
                              source_indices=list(range(6*i,6*i+6)),observed=obs,expected=str(exp))]
            links[g] = 5
            groups.append(dict(group=g,links=5,difference_sum=delta,expected=str(exp),observed=obs))
        return dict(ledger=ledger,links=links,groups=groups,support=dict(lines=120,groups=20,links=100)),dict(mean=delta/5)
    z,zs = invented([4,12,5,11,6,10])
    i,ins = invented([4,5,6,10,11,12])
    data = dict(views=dict(ZL_EVA=z,IT_EVA=i),summaries=dict(ZL_EVA=zs,IT_EVA=ins))
    result = evaluate(data,audit)
    assert result["outcome"]=="PERSISTS_IT"
    assert Fraction(result["common_gap"])==Fraction(22,5)
    data = dict(views=dict(ZL_EVA=z,IT_EVA=z),summaries=dict(ZL_EVA=zs,IT_EVA=zs))
    assert evaluate(data,audit)["outcome"]=="SMALL_COMMON_GAP"
    prior.selfcheck(audit)


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    assert reg["sources"]==sources()
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    allowed = reg["sources"][phase]
    assert len(allowed)==1
    if preflight:
        print(f"{phase}: geometry, distance and labeled permutation checks passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start = time.monotonic()
    consumed = []
    try:
        p,h = next(iter(allowed.items()))
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            journal.write(json.dumps(dict(path=p,digest=h))+"\n")
        consumed.append(p)
        with (ROOT/p).open("rb") as handle:
            blob = handle.read(prior.CAP+1)
        assert len(blob)<=prior.CAP and sha256(blob).hexdigest()==h
        with gzip.GzipFile(fileobj=BytesIO(blob)) as handle:
            decoded = handle.read(prior.CAP+1)
        assert len(decoded)<=prior.CAP
        result = evaluate(json.loads(decoded),audit)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"common-run glyph extent")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<prior.CAP
        base.write(output,result,True)
        assert time.monotonic()-start<60
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       summaries=result.get("summaries",{}),support=result["support"],
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
