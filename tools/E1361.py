"""Compare neighboring TRAIN line lengths with a fixed-inventory expectation."""
from collections import defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
from io import BytesIO
from itertools import combinations, permutations
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1190 as geometry, E1358 as prior

base = prior.base
OUT = "results/E1361"
REG = "data/metadata/E1361_registration.json"
SPLIT = "data/metadata/folio_split.json"
FOLDS = "data/metadata/E005_development_folds.json"
CAP = 4*1024**2


def packet(phase,v):
    return f"results/E1190/{phase}/{v}_readiness.json.gz"


def receipt_path(phase):
    return f"results/E1190/{phase}_complete.json"


def sources():
    result = {}
    for phase,status in (("producer","COMPLETE"),("auditor","AUDIT_PASS")):
        receipt = base.load(receipt_path(phase))
        assert receipt["status"]==status
        result[phase] = {p:receipt["outputs"][p] for p in (packet(phase,v) for v in prior.VIEWS)}
    return result


def distances(lengths,audit):
    observed = sum(abs(a-b) for a,b in zip(lengths,lengths[1:]))
    if audit:
        prefix = pair_sum = 0
        for i,length in enumerate(sorted(lengths)):
            pair_sum += i*length-prefix
            prefix += length
    else:
        pair_sum = sum(abs(a-b) for a,b in combinations(lengths,2))
    return observed,Fraction(2*pair_sum,len(lengths))


def prepare(data,v,split,folds,audit):
    by_group = defaultdict(list)
    by_locus = {}
    rows = data["rows"]
    assert len({r["source_index"] for r in rows})==len(rows)
    for r in rows:
        g,locus = r["group"],r["locus"]
        assert r["analysis_role"]==split[g]["split"]=="train"
        assert r["page"] in split[g]["pages"] and folds[g]==r["fold"]
        assert type(r["glyphs"]) is int and r["glyphs"]>=3 and locus not in by_locus
        by_group[g].append(r)
        by_locus[locus] = r
    ledger = {}
    for g,items in sorted(by_group.items()):
        chains = geometry.chain_loci(items,audit)
        assert chains==data["chains"][g]
        ledger[g] = []
        for loci in chains:
            lengths = [by_locus[locus]["glyphs"] for locus in loci]
            ledger[g].append(dict(loci=loci,lengths=lengths,
                             source_indices=[by_locus[locus]["source_index"] for locus in loci]))
    assert set(ledger)==set(data["chains"])
    links = {g:sum(len(r["loci"])-1 for r in paths) for g,paths in ledger.items()}
    movable = {g:sum(len(r["loci"])-1 for r in paths
               if len(r["loci"])>=3 and len(set(r["lengths"]))>1) for g,paths in ledger.items()}
    support = dict(lines=len(rows),groups=len(ledger),links=sum(links.values()),
                   linked_groups=sum(n>0 for n in links.values()),mobile_links=sum(movable.values()),
                   mobile_groups=sum(n>0 for n in movable.values()))
    assert (support["lines"],support["groups"],support["links"])==geometry.EXPECTED[v]
    assert support["linked_groups"]==data["support"]["linked_groups"]
    support["passes"] = (support["links"]>=100 and support["linked_groups"]>=15
                         and support["mobile_links"]>=40 and support["mobile_groups"]>=10)
    return dict(support=support,ledger=ledger,links=links)


def score(view,audit,seed):
    groups = []
    for g,paths in view["ledger"].items():
        observed,expected = 0,Fraction()
        for path in paths:
            obs,exp = distances(path["lengths"],audit)
            path.update(observed=obs,expected=str(exp))
            observed += obs
            expected += exp
        links = view["links"][g]
        if links:
            groups.append(dict(group=g,links=links,difference_sum=float(expected-observed),
                               observed=observed,expected=str(expected)))
    view["groups"] = groups
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summary = sampler([dict(group=r["group"],glyphs=r["links"],gain_bits=r["difference_sum"])
                       for r in groups],seed)["summary"]
    for field in ("observed","expected"):
        summary[field] = fsum(float(Fraction(row[field])/row["links"]) for row in groups)/len(groups)
    assert abs(summary["expected"]-summary["observed"]-summary["mean"])<1e-10
    return summary


def run(read,phase,audit):
    split = base.load(SPLIT)
    folds = base.load(FOLDS)["folds"]
    views = {v:prepare(read(packet(phase,v)),v,split,folds,audit) for v in prior.VIEWS}
    if not all(view["support"]["passes"] for view in views.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views=views,summaries={})
    summaries = {v:score(view,audit,1361000+i) for i,(v,view) in enumerate(views.items())}
    outcome = "UNRESOLVED"
    if all(r["mean"]>1 and r["low"]>0 for r in summaries.values()):
        outcome = "LOCAL_SIMILARITY"
    if all(r["mean"]<-1 and r["high"]<0 for r in summaries.values()):
        outcome = "LOCAL_ALTERNATION"
    return dict(outcome=outcome,views=views,summaries=summaries)


def selfcheck(audit):
    for ns in ([2],[3,8],[4,4,4],[6,6,11],[4,7,10,16],[4,14,6,15,9]):
        sums = [sum(abs(a-b) for a,b in zip(order,order[1:])) for order in permutations(ns)]
        assert distances(ns,audit)[1]==Fraction(sum(sums),len(sums))
    observed,expected = distances([4,5,9,10],audit)
    assert expected>observed and distances([10,9,5,4],audit)==(observed,expected)
    observed,expected = distances([4,10,5,9],audit)
    assert expected<observed


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    assert reg["sources"]==sources()
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    allowed = reg["sources"][phase]
    assert len(allowed)==2
    if preflight:
        print(f"{phase}: labeled permutation fixtures passed, two numeric inputs bound")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start = time.monotonic()
    consumed = []
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(p):
                assert time.monotonic()-start<60 and p in allowed and p not in consumed
                journal.write(json.dumps(dict(path=p,digest=allowed[p]))+"\n")
                journal.flush()
                consumed.append(p)
                with (ROOT/p).open("rb") as handle:
                    blob = handle.read(CAP+1)
                assert len(blob)<=CAP and sha256(blob).hexdigest()==allowed[p]
                with gzip.GzipFile(fileobj=BytesIO(blob)) as handle:
                    decoded = handle.read(CAP+1)
                assert len(decoded)<=CAP
                return json.loads(decoded)
            result = run(read,phase,audit)
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"local glyph extent")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<CAP
        base.write(output,result,True)
        assert time.monotonic()-start<60
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       summaries=result["summaries"],support={v:x["support"] for v,x in result["views"].items()},
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
