"""Score proper role-aware and blind endpoint-pair count laws."""
from collections import defaultdict
from fractions import Fraction as F
import gzip
from hashlib import sha256
from io import BytesIO
import json
from math import exp, fsum, log, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.shared_word_extent import nb_log
from tools import E1365 as prior

base = prior.base
OUT = "results/E1366"
REG = "data/metadata/E1366_registration.json"
CLOSURE = "data/metadata/E1365_exposure_and_closure.json"
FOLDS = "data/metadata/E005_development_folds.json"
SPLIT = "data/metadata/folio_split.json"
TYPES = prior.TYPES
CAP = 4*1024**2


def sources():
    c = base.load(CLOSURE)
    assert c["closed"] and c["auditor"]["status"]=="AUDIT_PASS"
    return {phase:c[phase]["outputs"] for phase in ("producer","auditor")}


def cells(rows,f,audit):
    components,groups = {},{}
    for t in TYPES:
        tagged = [r for r in rows if r["category"]==t]
        fit = [r for r in tagged if r["fold"]!=f]
        n = len(fit)
        groups[t] = len({r["group"] for r in fit})
        if audit:
            sums = [sum(r["K"][j]-3 for r in fit) for j in (0,1)]
        else:
            sums = [sum(r["K"][j]-3 for r in tagged)-
                    sum(r["K"][j]-3 for r in tagged if r["fold"]==f) for j in (0,1)]
        components[t] = dict(n=n,means=[str(F(s,n)) for s in sums] if n else [])
    denom = sum(c["n"] for c in components.values())+2
    for t,c in components.items():
        c["groups"] = groups[t]
        c["prior"] = str(F(c["n"]+1,denom))
    return components


def make_fit(ledger,folds,split,audit):
    rows = []
    for g,slots in ledger.items():
        assert set(slots)==set(TYPES) and all(slots.values())
        assert split[g]["split"]=="train"
        for t,items in slots.items():
            for r in items:
                assert r["category"]==t and r["group"]==g and len(r["K"])==len(r["source_indices"])==2
                assert all(3<=k<=n for k,n in zip(r["K"],r["lengths"],strict=True))
                assert r["preceding"].rsplit(".",1)[0]==r["locus"].rsplit(".",1)[0]
                assert r["locus"].rsplit(".",1)[0] in split[g]["pages"]
                rows.append(dict(group=g,category=t,fold=folds[g],K=r["K"],source_indices=r["source_indices"]))
    ids = [i for r in rows for i in r["source_indices"]]
    assert len(ids)==len(set(ids))
    fits = {f:cells(rows,f,audit) for f in sorted({r["fold"] for r in rows})}
    ready = all(c["n"]>=5 and c["groups"]>=3 and all(F(m)>0 for m in c["means"])
                for fs in fits.values() for c in fs.values())
    return rows,fits,ready


def count_probability(k,mu):
    x = k-3
    p = F(2)/(2+F(mu))
    return (x+1)*p*p*(1-p)**x


def contrasts(row,fit,audit):
    given = row["category"]
    if audit:
        probs = {t:[count_probability(k,m) for k,m in zip(row["K"],c["means"],strict=True)]
                 for t,c in fit.items()}
        products = {t:p[0]*p[1] for t,p in probs.items()}
        joint = log2(products[given]/sum(products[t]*F(c["prior"]) for t,c in fit.items()))
        final = log2(probs[given][1]/sum(probs[t][1]*F(c["prior"]) for t,c in fit.items()))
    else:
        values = {t:[nb_log(k-3,2,F(2)/F(m)) for k,m in zip(row["K"],c["means"],strict=True)]
                  for t,c in fit.items()}
        def difference(component):
            terms = [component[t]+log(float(F(c["prior"]))) for t,c in fit.items()]
            top = max(terms)
            blind = top+log(fsum(exp(x-top) for x in terms))
            return (component[given]-blind)/log(2)
        joint = difference({t:fsum(v) for t,v in values.items()})
        final = difference({t:v[1] for t,v in values.items()})
    drop = {t:F(c["means"][0])-F(c["means"][1]) for t,c in fit.items()}
    return dict(joint=joint,final=final,expected_drop_contrast=float(drop["MARKED"]-drop["GAP"]))


def score(rows,fits,audit,seed):
    groups = defaultdict(list)
    for r in rows:
        r["score"] = contrasts(r,fits[r["fold"]],audit)
        groups[r["group"]].append(r)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    return {k:sampler([dict(group=g,glyphs=len(rs),gain_bits=fsum(r["score"][k] for r in rs))
                       for g,rs in sorted(groups.items())],seed)["summary"]
            for k in ("joint","final","expected_drop_contrast")}


def evaluate(data,audit):
    folds = base.load(FOLDS)["folds"]
    split = base.load(SPLIT)
    views = {}
    for v in prior.length.VIEWS:
        row = data["views"][v]
        rows,fits,ready = make_fit(row["ledger"],folds,split,audit)
        assert len(row["ledger"])==row["support"]["original_groups"]
        assert all(sum(r["category"]==t for r in rows)==row["support"]["original"][t] for t in TYPES)
        views[v] = dict(rows=rows,fits=fits,ready=ready)
    result = dict(outcome="UNASSESSABLE_SUPPORT",views=views,summaries={})
    if not all(v["ready"] for v in views.values()):
        return result
    summaries = {v:score(r["rows"],r["fits"],audit,1366000+i) for i,(v,r) in enumerate(views.items())}
    vals = [s[k] for s in summaries.values() for k in ("joint","final")]
    outcome = "UNRESOLVED"
    if all(r["mean"]>.05 and r["low"]>0 for r in vals):
        outcome = "ROLE_PREDICTS_COUNTS"
    elif all(r["mean"]<-.05 and r["high"]<0 for r in vals):
        outcome = "BLIND_PREDICTS_COUNTS"
    elif all(r["low"]>=-.05 and r["high"]<=.05 for r in vals):
        outcome = "GAIN_SMALL"
    result.update(outcome=outcome,summaries=summaries)
    return result


def selfcheck(audit):
    records = [dict(fold=f,group=str(f),category=t,K=[5+f,4+f]) for f in range(3) for t in TYPES]
    fit = cells(records,2,audit)
    assert all(c==dict(n=2,groups=2,means=["5/2","3/2"],prior="1/2") for c in fit.values())
    assert abs(contrasts(records[0],fit,audit)["joint"])<1e-12
    fit["MARKED"]["means"] = ["5/2","1"]
    fit["GAP"]["means"] = ["5/2","6"]
    r = contrasts(dict(category="MARKED",K=[5,3]),fit,audit)
    assert r["expected_drop_contrast"]==5 and r["joint"]>0 and abs(r["joint"]-r["final"])<1e-12
    r = contrasts(dict(category="MARKED",K=[5,25]),fit,audit)
    assert r["joint"]<0


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    assert reg["sources"]==sources()
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    allowed = reg["sources"][phase]
    assert len(allowed)==1
    if preflight:
        print(f"{phase}: count likelihood, mixture and fold-exclusion fixtures passed")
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
            blob = handle.read(CAP+1)
        assert len(blob)<=CAP and sha256(blob).hexdigest()==h
        with gzip.GzipFile(fileobj=BytesIO(blob)) as handle:
            decoded = handle.read(CAP+1)
        assert len(decoded)<=CAP
        result = evaluate(json.loads(decoded),audit)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"endpoint count prediction")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<CAP
        base.write(output,result,True)
        assert time.monotonic()-start<60
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       summaries=result["summaries"],ready={v:r["ready"] for v,r in result["views"].items()},
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
