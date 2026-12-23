"""Compare proper literal word laws with identical conditional edge probabilities."""
from collections import defaultdict
from itertools import product
import json
from math import fsum, log2, prod
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1378 as prior

base,archive = prior.base,prior.archive
VIEWS = prior.VIEWS
OUT = "results/E1379"
REG = "data/metadata/E1379_registration.json"
CLOSURE = "data/metadata/E1378_exposure_and_closure.json"
EPS = 1e-12


def sources():
    c = base.load(CLOSURE)
    assert c["closed"] and c["auditor"]["status"]=="AUDIT_PASS"
    return {p:prior.prior.prior.prior.sources() | c[p]["outputs"] for p in ("producer","auditor")}


def matrices(model,role,audit):
    glyphs = prior.prior.GLYPHS
    row = model.vector if audit else model.row
    _,first = model.first(role) if audit else model.initial(role)
    full = np.asarray([[list(map(float,row(role,(a,b)))) for b in glyphs] for a in glyphs])
    first_context = np.asarray([list(map(float,row(role,(prior.prior.START,a)))) for a in glyphs])
    first = np.asarray(list(map(float,first)))
    assert abs(first.sum()-1)<1e-12 and first.shape==(len(glyphs),)
    assert np.max(np.abs(full.sum(axis=2)-1))<1e-12
    assert np.min(full[:,:,-1])>0
    return first,first_context,full,glyphs.index("q"),glyphs.index("y")


def emission_event(first,first_context,full,q,y,raw):
    entry = first[:,None]*first_context[:,:-1]
    entry[q,:] = 0.
    if raw:
        lead = first[q]*first_context[q,:-1]
        lead[q] = 0.
        entry += lead[:,None]*full[q,:,:-1]
    assert 0<entry.sum()<1
    advance = full[:,:,:-1]
    terminal = full[:,:,-1].copy()
    if raw:
        terminal += advance[:,:,y]*full[:,y,-1][None,:]
    terminal[:,y] = 0.
    return entry,advance,terminal


def integrate(entry,advance,terminal,audit,budget):
    if audit:
        value = np.zeros_like(entry)
        remaining = np.ones_like(entry)
        for i in range(8192):
            value = terminal+np.einsum("abc,bc->ab",advance,value)
            remaining = np.einsum("abc,bc->ab",advance,remaining)
            tail = float(np.sum(entry*remaining))
            if tail<=EPS:
                mass = float(np.sum(entry*value))
                break
            if i%64==0:
                budget()
        else:
            raise ArithmeticError("Backward normalizer tail exceeds cap")
    else:
        alive = entry.copy()
        terms = []
        for i in range(8192):
            terms.append(float(np.sum(alive*terminal)))
            alive = np.einsum("ab,abc->bc",alive,advance)
            tail = float(alive.sum())
            if tail<=EPS:
                mass = fsum(terms)
                break
            if i%64==0:
                budget()
        else:
            raise ArithmeticError("Forward normalizer tail exceeds cap")
    assert 0<mass<1 and 0<=tail<=EPS
    return dict(mass=mass,tail_bound=tail,iterations=i+1)


def normalizer(model,role,raw,audit,budget):
    return integrate(*emission_event(*matrices(model,role,audit),raw),audit,budget)


def probabilities(raw,core,w,c,role,raw_mass,core_mass,audit):
    a,b = (raw.lm_probability,core.lm_probability) if audit else (raw.probability,core.probability)
    original = a(w,role)
    alternatives = [a(x,role) for x in prior.forms(c)]
    assert original in alternatives
    assert alternatives[0]*alternatives[3]==alternatives[1]*alternatives[2]
    edge = original/sum(alternatives)
    p_core = float(b(c,role))/core_mass
    replacement = raw_mass*p_core*float(edge)
    assert 0<replacement<=1 and 0<original<=1
    # The full-word ratio equals the ratio of the canonical-core marginals.
    change = log2(replacement/float(original))
    check = log2(p_core/(float(sum(alternatives))/raw_mass))
    assert abs(change-check)<1e-10
    return float(original),replacement,float(edge),change


def evaluate(ids,fit_sets,targets,support,old,audit,seed,budget):
    assert ids==old["identities"] and support==old["support"]
    old_rows = {(r["source_index"],r["slot"]):r for r in old["rows"]}
    assert len(old_rows)==support["words"]
    strata = {s:defaultdict(list) for s in ("all","eligible","novel")}
    rows,normalizers = [],{}
    for f,train in fit_sets.items():
        raw = prior.fit(train,audit)
        core = prior.fit([dict(word=r["core"],context=r["context"]) for r in train if not r["why"]],audit)
        roles = sorted({r["context"] for r in targets[f]})
        norms = {r:[normalizer(raw,r,True,audit,budget),normalizer(core,r,False,audit,budget)] for r in roles}
        normalizers[str(f)] = norms
        cache = {}
        for r in targets[f]:
            entry = prior.project(r)
            old_r = old_rows[r["source_index"],r["slot"]]
            assert all(x==old_r[k] for k,x in entry.items())
            if r["why"]:
                entry["gain"] = 0.
                strata["all"][r["group"]].append(0.)
            else:
                role = r["context"]
                key = r["word"],role
                if key not in cache:
                    cache[key] = probabilities(raw,core,r["word"],r["core"],role,
                                               norms[role][0]["mass"],norms[role][1]["mass"],audit)
                a,b,edge,gain = cache[key]
                assert abs(edge-old_r["probabilities"][0])<1e-10
                entry.update(probabilities=[a,b],given_core_edge=edge,gain=gain)
                strata["all"][r["group"]].append(gain)
                strata["eligible"][r["group"]].append(gain)
                if r["novel"]:
                    strata["novel"][r["group"]].append(gain)
            rows.append(entry)
        budget()
        print(f,"fold word and canonical normalizers checked",flush=True)
    assert len(rows)==len(old_rows)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for s,groups in strata.items():
        rs = [dict(group=g,glyphs=len(xs),gain_bits=fsum(xs)) for g,xs in sorted(groups.items())]
        summaries[s] = sampler(rs,seed)["summary"]
        summaries[s]["negative_groups"] = sum(r["gain_bits"]<-1e-9*r["glyphs"] for r in rs)
    return dict(support=support,identities=ids,rows=rows,normalizers=normalizers),summaries


def run(read,phase,audit,budget):
    parent = read(f"{prior.OUT}/{phase}.json.gz")
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views,summaries = {},{}
    for i,v in enumerate(VIEWS):
        data = prior.prepare(read(f"results/E1165/v1/{v}/frame.json.gz"),split,folds,v)
        assert data[-1]["passes"]
        views[v],summaries[v] = evaluate(*data,parent["views"][v],audit,1379000+i,budget)
    vals = [x["novel"] for x in summaries.values()]
    outcome = "UNRESOLVED"
    if all(x["mean"]>.02 and x["low"]>0 for x in vals):
        outcome = "CORE_ADVANTAGE"
    elif all(x["mean"]<-.02 and x["high"]<0 for x in vals):
        outcome = "RAW_ADVANTAGE"
    return dict(outcome=outcome,views=views,summaries=summaries)


def selfcheck(audit):
    first = np.array([.25,.25,.5])
    first_context = np.tile([.1,.2,.2,.5],(3,1))
    full = np.tile([.1,.2,.2,.5],(3,3,1))
    for raw in (False,True):
        entry,advance,terminal = emission_event(first,first_context,full,0,1,raw)
        ans = integrate(entry,advance,terminal,audit,lambda:None)
        suffix = 1.2 if raw else 1.
        # At maturity the first b and every later b have the same distribution.
        exact = ((.75+.25*.4)*.5 if raw else .75*.5)*.6*suffix
        assert abs(ans["mass"]-exact)<1e-12
        prefix_sum = 0.
        letters = "qya"
        for n in range(1,9):
            for ids in product(range(3),repeat=n):
                w = "".join(letters[j] for j in ids)
                allowed = prior.canonical(w)[-1] is None if raw else (
                    n>=2 and not w.startswith("q") and not w.endswith("y"))
                if allowed:
                    prefix_sum += first[ids[0]]*prod(first_context[0,j] for j in ids[1:])*.5
        assert 0<=ans["mass"]-prefix_sum<=.5**8
    fit = [dict(word=w,context="SECOND_OTHER") for w in ("at","qaty","aty","bat","qtty")]
    raw = prior.fit(fit,audit)
    core = prior.fit([dict(word=prior.canonical(r["word"])[0],context=r["context"]) for r in fit],audit)
    a = normalizer(raw,"SECOND_OTHER",True,audit,lambda:None)["mass"]
    b = normalizer(core,"SECOND_OTHER",False,audit,lambda:None)["mass"]
    probs = [probabilities(raw,core,w,"at","SECOND_OTHER",a,b,audit) for w in prior.forms("at")]
    assert abs(sum(x[2] for x in probs)-1)<1e-12
    assert max(x[3] for x in probs)-min(x[3] for x in probs)<1e-12


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    assert reg["sources"]==sources()
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    allowed = reg["sources"][phase]
    assert len(allowed)==3
    if preflight:
        print(f"{phase}: geometric mass and matched literal edge fixtures passed")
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
            base.near(result,base.readgz(p),"literal canonical-core prediction")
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
