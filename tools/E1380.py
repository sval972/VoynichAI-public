"""Attribute canonical-core word scores to length and sequence at length."""
from collections import defaultdict
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1379 as prior

edge = prior.prior
base,archive = prior.base,prior.archive
VIEWS = prior.VIEWS
OUT = "results/E1380"
REG = "data/metadata/E1380_registration.json"
CLOSURE = "data/metadata/E1379_exposure_and_closure.json"
METRICS = ("total","length","sequence","length_minus_sequence")


def sources():
    c = base.load(CLOSURE)
    assert c["closed"] and c["auditor"]["status"]=="AUDIT_PASS"
    return {p:edge.prior.prior.prior.sources() | c[p]["outputs"] for p in ("producer","auditor")}


def coefficients(entry,advance,terminal,audit,max_n,budget):
    rates = []
    if audit:
        value = terminal.copy()
        remaining = np.ones_like(entry)
        for n in range(2,8194):
            rates.append(float(np.sum(entry*value)))
            remaining = np.einsum("abc,bc->ab",advance,remaining)
            tail = float(np.sum(entry*remaining))
            if n>=max_n and tail<=prior.EPS:
                break
            value = np.einsum("abc,bc->ab",advance,value)
            if n%64==0:
                budget()
        else:
            raise ArithmeticError("Backward length coefficients did not converge")
    else:
        alive = entry.copy()
        for n in range(2,8194):
            rates.append(float(np.sum(alive*terminal)))
            alive = np.einsum("ab,abc->bc",alive,advance)
            tail = float(alive.sum())
            if n>=max_n and tail<=prior.EPS:
                break
            if n%64==0:
                budget()
        else:
            raise ArithmeticError("Forward length coefficients did not converge")
    assert min(rates)>0 and n>=max_n and 0<=tail<=prior.EPS
    return rates,tail


def get_length(model,role,raw,audit,normalizer,max_n,budget):
    args = prior.emission_event(*prior.matrices(model,role,audit),raw)
    coeffs,tail = coefficients(*args,audit,max_n,budget)
    assert abs(fsum(coeffs)-normalizer["mass"])<1e-10
    rates = [x/normalizer["mass"] for x in coeffs]
    assert abs(fsum(rates)-1)<1e-10
    return dict(rates=rates,tail_bound=tail)


def summarize(strata,audit,seed):
    sampler = base.reference_bootstrap if audit else base.bootstrap
    result = {}
    for s,groups in strata.items():
        summaries = {}
        for k in METRICS:
            rs = [dict(group=g,glyphs=len(rows),gain_bits=fsum(r[k] for r in rows))
                  for g,rows in sorted(groups.items())]
            summaries[k] = sampler(rs,seed)["summary"]
            summaries[k]["negative_groups"] = sum(r["gain_bits"]<-1e-9*r["glyphs"] for r in rs)
        result[s] = summaries
    return result


def run_view(frame,old,v,audit,budget,seed):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    ids,fit_sets,targets,support = edge.prepare(frame,split,folds,v)
    assert support==old["support"] and support["passes"] and ids==old["identities"]
    index = {(r["source_index"],r["slot"]):r for r in old["rows"]}
    assert len(index)==support["words"]
    strata = {s:defaultdict(list) for s in ("all","eligible","novel")}
    length_tables,rows = {},[]
    for f,train in fit_sets.items():
        raw = edge.fit(train,audit)
        core = edge.fit([dict(word=r["core"],context=r["context"]) for r in train if not r["why"]],audit)
        lengths = defaultdict(lambda:2)
        for r in targets[f]:
            if not r["why"]:
                role = r["context"]
                lengths[role] = max(lengths[role],len(r["core"]))
        norm = old["normalizers"][str(f)]
        length_tables[str(f)] = {}
        for role,cap in sorted(lengths.items()):
            length_tables[str(f)][role] = [
                get_length(m,role,is_raw,audit,z,cap,budget)
                for m,is_raw,z in zip((raw,core),(True,False),norm[role],strict=True)]
        for r in targets[f]:
            info = edge.project(r)
            orig = index[r["source_index"],r["slot"]]
            assert all(x==orig[k] for k,x in info.items())
            if r["why"]:
                length = 0.
            else:
                n = len(r["core"])
                probs = [t["rates"][n-2] for t in length_tables[str(f)][r["context"]]]
                length = log2(probs[1]/probs[0])
                info.update(core_length=n,length_probabilities=probs)
            total = orig["gain"]
            seq = total-length
            assert abs(total-length-seq)<1e-12
            values = dict(total=total,length=length,sequence=seq,length_minus_sequence=length-seq)
            rows.append(dict(info,**values))
            for s in ("all","eligible","novel") if r["novel"] else (
                    ("all",) if r["why"] else ("all","eligible")):
                strata[s][r["group"]].append(values)
        budget()
        print(v,f,"verified core-length coefficients",flush=True)
    assert len(rows)==len(index)
    return dict(rows=rows,length_tables=length_tables,identities=ids,support=support),summarize(strata,audit,seed)


def decide(summaries):
    vals = [s["novel"] for s in summaries.values()]
    if all(r["length"]["mean"]<-.02 and r["length"]["high"]<0 and
           r["length_minus_sequence"]["high"]<0 for r in vals):
        return "LENGTH_LOSS_DOMINATES"
    if all(r["sequence"]["mean"]<-.02 and r["sequence"]["high"]<0 and
           r["length_minus_sequence"]["low"]>0 for r in vals):
        return "SEQUENCE_LOSS_DOMINATES"
    return "UNRESOLVED"


def run(read,phase,audit,budget):
    parent = read(f"{prior.OUT}/{phase}.json.gz")
    views,summaries = {},{}
    for i,v in enumerate(VIEWS):
        views[v],summaries[v] = run_view(read(f"results/E1165/v1/{v}/frame.json.gz"),
                                        parent["views"][v],v,audit,budget,1380000+i)
        for s in summaries[v]:
            assert abs(summaries[v][s]["total"]["mean"]-parent["summaries"][v][s]["mean"])<1e-10
    return dict(outcome=decide(summaries),views=views,summaries=summaries)


def selfcheck(audit):
    first = np.array([.25,.25,.5])
    fc = np.tile([.1,.2,.2,.5],(3,1))
    full = np.tile([.1,.2,.2,.5],(3,3,1))
    for raw in (False,True):
        args = prior.emission_event(first,fc,full,0,1,raw)
        rates,tail = coefficients(*args,audit,8,lambda:None)
        exact_mass = ((.75+.25*.4)*.5 if raw else .75*.5)*.6*(1.2 if raw else 1.)
        assert all(abs(p-exact_mass*.5**(i+1))<1e-13 for i,p in enumerate(rates))
        assert abs(fsum(rates)-exact_mass)<=tail+1e-15


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    assert reg["sources"]==sources()
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    allowed = reg["sources"][phase]
    assert len(allowed)==3
    if preflight:
        print(f"{phase}: geometric length coefficient and mass fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start = time.monotonic()
    consumed = []
    def budget():
        assert time.monotonic()-start<150
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(p):
                budget()
                assert p in allowed and p not in consumed
                journal.write(json.dumps(dict(path=p,digest=allowed[p]))+"\n")
                journal.flush()
                consumed.append(p)
                return json.loads(archive.read_once(p,allowed[p],cap=8*1024**2))
            result = run(read,phase,audit,budget)
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"core length versus sequence")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<8*1024**2
        base.write(output,result,True)
        budget()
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
