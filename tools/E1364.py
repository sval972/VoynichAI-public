"""Test line shortening at marked breaks versus gaps in eligible TRAIN runs."""
from collections import Counter, defaultdict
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
from tools import E1361 as prior, E1362 as paired

base = prior.base
OUT = "results/E1364"
REG = "data/metadata/E1364_registration.json"
EDGE_MANIFEST = "results/E1108/manifest.json"
VIEWS = prior.prior.VIEWS


def edge_path(v):
    return f"results/E1108/v1/{v}/boundary_eligibility.json.gz"


def sources():
    bindings = base.load(EDGE_MANIFEST)["bindings"]
    return {phase:paths | {edge_path(v):bindings[edge_path(v)] for v in VIEWS}
            for phase,paths in paired.sources().items()}


def category(row):
    if row is None:
        return "UNMATCHED"
    nxt = row["next_locus"]
    if nxt is not None:
        page,n = row["locus"].rsplit(".",1)
        next_page,m = nxt.rsplit(".",1)
        assert page==next_page==row["page"] and int(n)+1==int(m)
    if row["reason"]=="paragraph_boundary":
        assert not row["eligible"] and nxt is not None
        return "MARKED"
    if row["reason"]=="no_eligible_consecutive_next":
        assert not row["eligible"] and nxt is None
        return "GAP"
    assert row["reason"] is None and row["eligible"] and nxt is not None
    return "CONTINUATION"


def prepare(archive,edges,audit):
    rows = {r["locus"]:r for r in edges}
    assert len(rows)==len(edges)
    predecessors = {r["next_locus"]:r["locus"] for r in edges if r["eligible"]} if audit else {}
    if audit:
        assert len(predecessors)==sum(r["eligible"] for r in edges)
    ledger = []
    membership = {locus for paths in archive["ledger"].values() for r in paths for locus in r["loci"]}
    assert len(membership)==archive["support"]["lines"]
    for g,paths in archive["ledger"].items():
        for run in paths:
            loci = run["loci"]
            for locus in loci:
                if locus in rows:
                    assert rows[locus]["group"]==g and locus.rsplit(".",1)[0]==rows[locus]["page"]
            for a,b in zip(loci,loci[1:]):
                if audit:
                    assert predecessors[b]==a
                else:
                    assert rows[a]["eligible"] and rows[a]["next_locus"]==b
            r = rows.get(loci[-1])
            label = category(r)
            if label=="CONTINUATION":
                assert r["next_locus"] not in membership
            item = dict(group=g,locus=loci[-1],run_size=len(loci),category=label,
                        successor=r["next_locus"] if r else None,source_indices=run["source_indices"][-2:])
            if len(loci)>1:
                item["preceding"] = loci[-2]
                item["lengths"] = run["lengths"][-2:]
            ledger.append(item)
    assert sum(x["run_size"]-1 for x in ledger)==archive["support"]["links"]
    by_group = defaultdict(lambda:defaultdict(list))
    eligible = [r for r in ledger if r["run_size"]>1]
    for r in eligible:
        by_group[r["group"]][r["category"]].append(r)
    common = {g:slots for g,slots in by_group.items() if slots["MARKED"] and slots["GAP"]}
    support = dict(endpoints=len(eligible),singletons=len(ledger)-len(eligible),
                   counts=dict(Counter(r["category"] for r in eligible)),common_groups=len(common),
                   matched_marked=sum(len(x["MARKED"]) for x in common.values()),
                   matched_gap=sum(len(x["GAP"]) for x in common.values()))
    support["passes"] = support["common_groups"]>=8 and min(support["matched_marked"],support["matched_gap"])>=15
    return ledger,common,support


def score(common,audit,seed):
    groups = {}
    for g,slots in sorted(common.items()):
        means = {}
        for label in ("MARKED","GAP"):
            pairs = [r["lengths"] for r in slots[label]]
            n = len(pairs)
            if audit:
                a,b = map(sum,zip(*pairs))
                means[label] = Fraction(a-b,n)
            else:
                means[label] = Fraction(sum(a-b for a,b in pairs),n)
        groups[g] = means | {"difference":means["MARKED"]-means["GAP"]}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    return {k:sampler([dict(group=g,glyphs=1,gain_bits=float(r[k]))
                       for g,r in groups.items()],seed)["summary"] for k in ("MARKED","GAP","difference")}


def run(archive,edges,audit):
    prepared = {v:prepare(archive["views"][v],edges[v],audit) for v in VIEWS}
    result = dict(outcome="UNASSESSABLE_SUPPORT",support={v:p[2] for v,p in prepared.items()},
                  ledger={v:p[0] for v,p in prepared.items()},summaries={})
    if not all(r["passes"] for r in result["support"].values()):
        return result
    summaries = {v:score(prepared[v][1],audit,1364000+i) for i,v in enumerate(VIEWS)}
    vals = [s["difference"] for s in summaries.values()]
    outcome = "UNRESOLVED"
    if all(r["mean"]>2 and r["low"]>0 for r in vals):
        outcome = "MARKED_SHORTENING"
    elif all(r["mean"]<-2 and r["high"]<0 for r in vals):
        outcome = "GAP_SHORTENING"
    elif all(r["low"]>=-2 and r["high"]<=2 for r in vals):
        outcome = "SMALL_TYPE_DIFFERENCE"
    result.update(outcome=outcome,summaries=summaries)
    return result


def selfcheck(audit):
    def row(locus,nxt,reason):
        return dict(locus=locus,next_locus=nxt,reason=reason,page="f1r",group="g",eligible=reason is None)
    edges = [row("f1r.1","f1r.2",None),row("f1r.2","f1r.3","paragraph_boundary"),
             row("f1r.3",None,"no_eligible_consecutive_next"),row("f1r.4","f1r.5",None)]
    assert [category(r) for r in edges]+[category(None)]==["CONTINUATION","MARKED","GAP","CONTINUATION","UNMATCHED"]
    runs = [dict(loci=["f1r.1","f1r.2"],lengths=[12,4],source_indices=[1,2]),
            dict(loci=["f1r.3"],lengths=[7],source_indices=[3]),
            dict(loci=["f1r.4"],lengths=[6],source_indices=[4])]
    view = dict(ledger={"g":runs},support=dict(lines=4,links=1))
    data = run(dict(views={v:view for v in VIEWS}),{v:edges for v in VIEWS},audit)
    assert data["outcome"]=="UNASSESSABLE_SUPPORT" and data["summaries"]=={}
    assert all(r["counts"]=={"MARKED":1} and r["singletons"]==2 for r in data["support"].values())
    s = score({"g":{"MARKED":[{"lengths":[12,4]}],"GAP":[{"lengths":[8,6]}]}},audit,1)
    assert s["difference"]["mean"]==6


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    assert reg["sources"]==sources()
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    allowed = reg["sources"][phase]
    assert len(allowed)==3
    if preflight:
        print(f"{phase}: category, identity, score and support fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start = time.monotonic()
    consumed = []
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(p):
                assert p in allowed and p not in consumed and time.monotonic()-start<60
                journal.write(json.dumps(dict(path=p,digest=allowed[p]))+"\n")
                journal.flush()
                consumed.append(p)
                with (ROOT/p).open("rb") as handle:
                    blob = handle.read(prior.CAP+1)
                assert len(blob)<=prior.CAP and sha256(blob).hexdigest()==allowed[p]
                with gzip.GzipFile(fileobj=BytesIO(blob)) as handle:
                    decoded = handle.read(prior.CAP+1)
                assert len(decoded)<=prior.CAP
                return json.loads(decoded)
            archive = read(f"{prior.OUT}/{phase}.json.gz")
            result = run(archive,{v:read(edge_path(v)) for v in VIEWS},audit)
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"marked run breaks")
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
