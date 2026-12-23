"""Test shared word counts conditional on the vector of glyph lengths."""
from collections import defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
from io import BytesIO
from itertools import product
import json
from math import factorial, fsum, lgamma, log, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics.count_hidden import group_component
from src.statistics.shared_word_extent import nb_log
from tools.E1180_oracle import group_component as balanced_component
from tools import E1358 as prior, E1359 as matched

base = prior.base
OUT = "results/E1360"
REG = "data/metadata/E1360_registration.json"
E1129 = "results/E1129/production_output_freeze.json"
METRICS = ("joint","length","conditional")
CAP = 16*1024**2


def summary(v):
    return f"results/E1129/v1/{v}/summary.json"


def sources():
    old = base.load(E1129)["bindings"]
    return {p:h for p,h in matched.sources().items()
            if p.startswith(prior.OUT+"/") or "/fit_fold" in p} | {
            summary(v):old[summary(v)] for v in prior.VIEWS}


def close(x,y):
    assert abs(x-y)<1e-9,(x,y)


def components(counts,curves,mu,audit,budget):
    rate = 2/Fraction(mu)
    n,total = len(counts),sum(counts)
    logpriors = [nb_log(x,2,rate) for x in range(max(map(len,curves)))]
    independent = fsum(logpriors[x] for x in counts)
    if audit:
        shared = (lgamma(total+2)+2*log(float(rate))
                  -(total+2)*log(float(rate+n))-fsum(lgamma(x+1) for x in counts))
    else:
        past = 0
        terms = []
        for i,x in enumerate(counts):
            terms.append(nb_log(x,2+past,rate+i))
            past += x
        shared = fsum(terms)
    coefficients,shifts = [],[]
    for q in curves:
        assert min(q)>0
        close(fsum(q),1)
        likelihood = [log(p)-logpriors[x] for x,p in enumerate(q)]
        shift = max(likelihood)
        shifts.append(shift)
        coefficients.append([p-shift-lgamma(x+1) for x,p in enumerate(likelihood)])
    integrate = balanced_component if audit else group_component
    norm = integrate(coefficients,mu,budget)
    assert norm["maximum_total_excess"]==sum(len(q)-1 for q in curves)
    joint = (shared-independent)/log(2)
    length = fsum((norm["log_probability"],*shifts))/log(2)
    if n==1:
        close(joint,0)
        close(length,0)
        joint = length = 0.
    return dict(joint=joint,length=length,conditional=joint-length)


def run_view(old,fits,projected,audit,budget):
    groups = {g["group"]:g for g in old["groups"]}
    assert len(groups)==len(old["groups"])==projected["groups"]
    fold_of = {i:f for f,fp in enumerate(fits) for i in fp["evaluation_source_indices"]}
    assert all(fp["fold"]==f for f,fp in enumerate(fits))
    rows = projected["rows"]
    assert len(rows)==len(fold_of)==len({r["source_index"] for r in rows})==old["lines"]
    assert set(fold_of)=={r["source_index"] for r in rows}
    by_group = defaultdict(list)
    for row in rows:
        g = row["group"]
        assert groups[g]["fold"]==fold_of[row["source_index"]]
        by_group[g].append(row)
    assert set(by_group)==set(groups)
    for f,fp in enumerate(fits):
        assert sorted(g for g,r in groups.items() if r["fold"]==f)==fp["evaluation_groups"]
        assert sum(r["lines"] for r in groups.values() if r["fold"]==f)==len(fp["evaluation_source_indices"])
    assert sum(r["N"] for r in rows)==old["glyphs"]
    output = {}
    for g,rs in sorted(by_group.items()):
        budget()
        f = groups[g]["fold"]
        n = len(rs)
        assert n==groups[g]["lines"] and sum(r["N"] for r in rs)==groups[g]["glyphs"]
        qs = [projected["curves"][str(f)][str(r["N"])]["WORD"] for r in rs]
        xs = [r["K"]-3 for r in rs]
        assert all(len(q)==r["N"]-2 and 0<=x<len(q) for q,r,x in zip(qs,rs,xs))
        scores = components(xs,qs,fits[f]["WORD"]["mu"],audit,budget)
        close(scores["joint"]/n,groups[g]["gains"]["full"])
        output[g] = dict(lines=n,fold=f,glyphs=groups[g]["glyphs"],**scores)
    close(fsum(g["joint"]/g["lines"] for g in output.values())/len(output),
          old["gains"]["full"]["equal_group"])
    return output


def verdict(summaries):
    vals = [v["conditional"] for v in summaries.values()]
    if all(r["mean"]>.05 and r["low"]>0 for r in vals):
        return "SHARED_CONDITIONAL_ADVANTAGE"
    if all(r["mean"]<-.05 and r["high"]<0 for r in vals):
        return "INDEPENDENT_CONDITIONAL_ADVANTAGE"
    if all(r["low"]>=-.05 and r["high"]<=.05 for r in vals):
        return "CONDITIONAL_GAIN_SMALL"
    return "UNRESOLVED"


def run(read,audit,budget):
    phase = "auditor" if audit else "producer"
    projection = read(f"{prior.OUT}/{phase}.json.gz")
    sampler = base.reference_bootstrap if audit else base.bootstrap
    views,summaries = {},{}
    for i,v in enumerate(prior.VIEWS):
        groups = run_view(read(summary(v)),[read(prior.fit(v,f)) for f in range(5)],
                          projection["views"][v],audit,budget)
        views[v] = groups
        summaries[v] = {k:sampler([dict(group=g,glyphs=r["lines"],gain_bits=r[k])
                                   for g,r in groups.items()],1360000+i)["summary"]
                        for k in METRICS}
    return dict(outcome=verdict(summaries),summaries=summaries,views=views)


def selfcheck(audit):
    # Exact NB2 and shared joint at beta=1, two Poisson draws.
    curves = [[Fraction(1,4),Fraction(3,4)],[Fraction(2,3),Fraction(1,3)]]
    def independent(x):
        return Fraction(x+1,2**(x+2))
    def ratio(x,y):
        return (Fraction(factorial(x+y+1),3**(x+y+2)*factorial(x)*factorial(y)) /
                (independent(x)*independent(y)))
    expected = sum(curves[0][x]*curves[1][y]*ratio(x,y) for x,y in product(range(2),repeat=2))
    test = components([1,0],curves,"2",audit,lambda:None)
    close(test["length"],log2(expected))
    close(test["joint"],log2(ratio(1,0)))
    close(test["conditional"],log2(ratio(1,0)/expected))
    assert components([1],curves[:1],"2",audit,lambda:None)==dict.fromkeys(METRICS,0.)


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    assert reg["sources"]==sources() and len(reg["sources"])==14
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    allowed = {p:h for p,h in reg["sources"].items()
               if not p.startswith(prior.OUT+"/") or p.endswith("/"+phase+".json.gz")}
    assert len(allowed)==13
    if preflight:
        print(f"{phase}: exhaustive rational fixture, singleton and 13 phase inputs bound")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start = time.monotonic()
    consumed = []
    def budget():
        assert time.monotonic()-start<60
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(p):
                budget()
                assert p in allowed and p not in consumed
                journal.write(json.dumps(dict(path=p,digest=allowed[p]))+"\n")
                journal.flush()
                consumed.append(p)
                with (ROOT/p).open("rb") as handle:
                    blob = handle.read(CAP+1)
                assert len(blob)<=CAP and sha256(blob).hexdigest()==allowed[p]
                if p.endswith(".gz"):
                    with gzip.GzipFile(fileobj=BytesIO(blob)) as handle:
                        blob = handle.read(CAP+1)
                assert len(blob)<=CAP
                return json.loads(blob)
            result = run(read,audit,budget)
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"shared counts given length")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<2*1024**2
        base.write(output,result,True)
        budget()
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       summaries=result["summaries"],outputs={output:base.sha(output)},
                       sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
