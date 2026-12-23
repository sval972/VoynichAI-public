"""Attribute neighboring line-length similarity with fixed run endpoints."""
from fractions import Fraction
from itertools import permutations
import json
from math import fsum
from pathlib import Path
import sys
import time
import gzip
from hashlib import sha256
from io import BytesIO

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1361 as prior, E1362 as paired

base = prior.base
OUT = "results/E1363"
REG = "data/metadata/E1363_registration.json"
METRICS = ("full","endpoint","residual","interior")


def contrasts(lengths,audit):
    observed,expected = prior.distances(lengths,audit)
    if len(lengths)<=2:
        return dict.fromkeys(METRICS,Fraction())
    inner = lengths[1:-1]
    interior_observed,interior_expected = prior.distances(inner,audit)
    a,b = lengths[0],lengths[-1]
    if audit:
        end_total = sum(abs(x-y) for x in (a,b) for y in inner)
    else:
        end_total = sum(abs(a-x)+abs(x-b) for x in inner)
    fixed = interior_expected+Fraction(end_total,len(inner))
    result = dict(full=expected-observed,endpoint=expected-fixed,residual=fixed-observed,
                  interior=interior_expected-interior_observed)
    assert result["full"]==result["endpoint"]+result["residual"]
    return result


def support(view):
    mobile = [sum(len(r["lengths"])-1 for r in paths if len(set(r["lengths"][1:-1]))>=2)
              for paths in view["ledger"].values()]
    return dict(lines=view["support"]["lines"],links=view["support"]["links"],
                linked_groups=view["support"]["linked_groups"],mobile_links=sum(mobile),
                mobile_groups=sum(n>0 for n in mobile))


def score(view,audit,seed):
    groups = {}
    for g,paths in view["ledger"].items():
        totals = dict.fromkeys(METRICS,Fraction())
        for r in paths:
            obs,exp = prior.distances(r["lengths"],audit)
            assert obs==r["observed"] and exp==Fraction(r["expected"])
            row = contrasts(r["lengths"],audit)
            r["endpoint_fixed"] = {k:str(x) for k,x in row.items()}
            for k in METRICS:
                totals[k] += row[k]
        links = view["links"][g]
        if links:
            old = next(r for r in view["groups"] if r["group"]==g)
            assert old["links"]==links and abs(float(totals["full"])-old["difference_sum"])<1e-10
            groups[g] = dict(links=links,totals=totals)
    assert len(groups)==view["support"]["linked_groups"]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {k:sampler([dict(group=g,glyphs=r["links"],gain_bits=float(r["totals"][k]))
                            for g,r in groups.items()],seed)["summary"] for k in METRICS}
    for k in ("mean","pooled"):
        assert abs(summaries["full"][k]-fsum(summaries[x][k] for x in ("endpoint","residual")))<1e-10
    return summaries


def evaluate(data,audit):
    views = data["views"]
    gates = {v:support(view) for v,view in views.items()}
    result = dict(outcome="UNASSESSABLE_SUPPORT",support=gates,summaries={})
    if not all(r["mobile_links"]>=40 and r["mobile_groups"]>=10 for r in gates.values()):
        return result
    summaries = {v:score(views[v],audit,1363000+i) for i,v in enumerate(prior.prior.VIEWS)}
    for v,s in summaries.items():
        assert abs(s["full"]["mean"]-data["summaries"][v]["mean"])<1e-10
    vals = [s["residual"] for s in summaries.values()]
    outcome = "UNRESOLVED"
    if all(r["mean"]>.5 and r["low"]>0 for r in vals):
        outcome = "RESIDUAL_LOCAL_SIMILARITY"
    elif all(r["mean"]<-.5 and r["high"]<0 for r in vals):
        outcome = "RESIDUAL_LOCAL_ALTERNATION"
    elif all(r["low"]>=-.5 and r["high"]<=.5 for r in vals):
        outcome = "RESIDUAL_SMALL"
    return dict(outcome=outcome,support=gates,summaries=summaries,
                ledger={v:view["ledger"] for v,view in views.items()})


def selfcheck(audit):
    def total(lengths):
        return sum(abs(x-y) for x,y in zip(lengths,lengths[1:]))
    for ns in ([4],[4,8],[4,8,11],[2,8,4,11],[4,9,9,13,4],[4,5,9,10,15,16]):
        result = contrasts(ns,audit)
        fixed = [total([ns[0],*p,ns[-1]]) for p in permutations(ns[1:-1])] if len(ns)>1 else [0]
        assert result["residual"]==Fraction(sum(fixed),len(fixed))-total(ns)
        assert result==contrasts(ns[::-1],audit)
    assert contrasts([3,4,9,10],audit)["residual"]>0
    assert contrasts([3,9,4,10],audit)["residual"]<0


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    assert reg["sources"]==paired.sources()
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    allowed = reg["sources"][phase]
    assert len(allowed)==1
    if preflight:
        print(f"{phase}: exhaustive fixed-endpoint permutation checks passed")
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
            base.near(result,base.readgz(p),"fixed-endpoint glyph extent")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<prior.CAP
        base.write(output,result,True)
        assert time.monotonic()-start<60
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       summaries=result["summaries"],support=result["support"],
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
