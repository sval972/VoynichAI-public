"""Generate projected tails and check near-edit concentration and exact repeats."""
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
from math import comb, fsum
from pathlib import Path
from random import Random
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1371 as prior, E1368 as pool
from src.statistics.cross_line_collision import envelope

base, archive = prior.base,prior.archive
VIEWS = prior.VIEWS
OUT = "results/E1372"
REG = "data/metadata/E1372_registration.json"
CLOSURE = "data/metadata/E1371_exposure_and_closure.json"
MODELS = ("EDIT","EXACT","REDRAW")
METRICS = ("substitution","pool","concentration","repeats")


def sources():
    c = base.load(CLOSURE)
    assert c["closed"] and c["closure_status"]=="AUDIT_FAILED_ORIGINAL_PARTIAL"
    assert ".ZL_EVA.edit_exact.negative_groups" in c["auditor_failure"]["error"]
    assert c["partial_verification"]["outcome_and_views_compared_before_failure"]
    return prior.prior.sources() | c["producer"]["outputs"]


def gate(result,audit):
    bound = base.load(CLOSURE)["partial_verification"]["row_tolerance_bits"]
    assert bound==1e-9 and result["outcome"]=="EDIT_WINS"
    sampler = base.reference_bootstrap if audit else base.bootstrap
    cert = {}
    for i,v in enumerate(VIEWS):
        rows = defaultdict(list)
        for r in result["views"][v]["rows"]:
            rows[r["group"]].append(r)
        cert[v] = {}
        for k in ("edit_redraw","edit_exact"):
            summary = sampler([dict(group=g,glyphs=sum(r["slots"] for r in rs),
                                    gain_bits=fsum(r[k] for r in rs)) for g,rs in sorted(rows.items())],
                              1371000+i)["summary"]
            for field in ("mean","low","high","pooled"):
                assert abs(summary[field]-result["summaries"][v][k][field])<bound
            values = [fsum(r[k] for r in rs)/sum(r["slots"] for r in rs) for rs in rows.values()]
            cert[v][k] = dict(summary={a:summary[a] for a in ("mean","low","high","pooled")},
                              effective_ties=sum(abs(x)<=bound for x in values))
            assert summary["mean"]-bound>.01 and summary["low"]-bound>0
    return cert


def cumulative(weights):
    names,ends = [],[]
    total = F()
    for w,x in sorted(weights.items()):
        if x:
            total += x
            names.append(w)
            ends.append(total)
    assert total>0
    return names,tuple(float(x/total) for x in ends)


def draw(table,u,audit):
    words,ends = table
    if audit:
        lo,hi = 0,len(ends)
        while lo<hi:
            mid = (lo+hi)//2
            if u<ends[mid]:
                hi = mid
            else:
                lo = mid+1
        i = lo
    else:
        i = bisect_right(ends,u)
    return words[i]


def synthetic(mask,anchor_u,tape,base_table,edit_tables,audit):
    anchor = draw(base_table,anchor_u,audit)
    result = {m:[] for m in MODELS}
    for known,(u,choose,change) in zip(mask,tape,strict=True):
        bg = draw(base_table,u,audit) if known else None
        result["REDRAW"].append(bg)
        result["EXACT"].append(anchor if known and choose<.25 else bg)
        result["EDIT"].append(draw(edit_tables[anchor],change,audit) if known and choose<.25 else bg)
    return result


def metrics(lines,audit):
    groups = defaultdict(lambda:dict(pairs=0,substitution=0,repeats=0,
                                    opportunities=Counter(),words=defaultdict(Counter)))
    for g,line in lines:
        row = groups[g]
        row["pairs"] += comb(len(line),2)
        lengths = defaultdict(list)
        for w in line:
            if w is not None:
                lengths[len(w)].append(w)
        for n,words in lengths.items():
            c = Counter(words)
            row["words"][n].update(c)
            row["opportunities"][n] += comb(len(words),2)
            row["repeats"] += sum(comb(k,2) for k in c.values())
            row["substitution"] += sum(pool.prior.edit(a,b,audit) for a,b in combinations(words,2))
    output = {}
    for g,r in sorted(groups.items()):
        expected = F()
        for n,k in r["opportunities"].items():
            if k:
                c = r["words"][n]
                expected += F(k*pool.substitutes(c,audit),comb(c.total(),2))
        output[g] = dict(pairs=r["pairs"],substitution=r["substitution"],repeats=r["repeats"],
                         pool=str(expected),concentration=str(r["substitution"]-expected))
    rates = {k:fsum(float(1000*F(r[k])/r["pairs"]) for r in output.values())/len(output)
             for k in METRICS}
    assert abs(rates["substitution"]-rates["pool"]-rates["concentration"])<1e-10
    return dict(groups=output,**rates)


def flag(s):
    x,mid = s["observed"],s["median"]
    if s["low"]<=x<=s["high"] and abs(x-mid)<=2:
        return "WITHIN"
    if x>s["high"] and x-mid>2:
        return "UNDER"
    if x<s["low"] and mid-x>2:
        return "OVER"
    return "UNRESOLVED"


def score_view(frame,v,i,original,audit,budget):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    ids,fits,coverage,support = prior.prepare(frame,v,split,folds)
    assert ids==original["identity"] and support==original["support"]
    given = {r["source_index"]:r for r in original["rows"]}
    by_fold = defaultdict(list)
    actual = []
    for row in frame:
        idx,f,g = row["source_index"],row["fold"],row["group"]
        tail = [w if w in fits[f] else None for w in prior.old.u.words(row["line"])[1:]]
        record = given[idx]
        assert (record["fold"],record["group"],record["slots"],record["known"])==(
            f,g,len(tail),sum(w is not None for w in tail))
        actual.append((g,tail))
        by_fold[f].append((idx,g,[w is not None for w in tail]))
    obs = metrics(actual,audit)
    cohorts = [{m:[] for m in MODELS} for _ in range(39)]
    hashes = {}
    for f,counts in fits.items():
        kernel = prior.kernel(counts,audit)
        frozen = original["fit"][str(f)]
        assert frozen==dict(vocabulary=len(counts),fitting_tokens=counts.total(),
                            undirected_edges=sum(len(r)-1 for r in kernel.values())//2)
        table = cumulative(counts)
        edit_tables = {a:cumulative(row) for a,row in kernel.items()}
        for k in range(39):
            rng = Random(1372000+1000000*i+1000*f+k)
            h = sha256()
            for idx,g,mask in by_fold[f]:
                a = rng.random()
                tape = [(rng.random(),rng.random(),rng.random()) for _ in mask]
                lines = synthetic(mask,a,tape,table,edit_tables,audit)
                for m in MODELS:
                    cohorts[k][m].append((g,lines[m]))
                h.update(json.dumps([idx,lines],ensure_ascii=True,separators=(",",":")).encode("ascii")+b"\n")
            hashes[f"{f}/{k}"] = h.hexdigest()
            budget()
        print(v,f,"sampled all 39 projected cohorts",flush=True)
    summaries,cohort_records = {},{}
    for m in MODELS:
        cs = []
        for cohort in cohorts:
            sim = metrics(cohort[m],audit)
            assert {g:r["pairs"] for g,r in sim["groups"].items()}=={
                g:r["pairs"] for g,r in obs["groups"].items()}
            cs.append(sim)
            budget()
        cohort_records[m] = cs
        summaries[m] = {k:envelope(obs[k],[c[k] for c in cs]) for k in METRICS}
        for k in ("concentration","repeats"):
            summaries[m][k]["flag"] = flag(summaries[m][k])
    return dict(observed=obs,cohorts=cohort_records,summaries=summaries,draw_hashes=hashes,
                generated_lines=sum(len(c[m]) for c in cohorts for m in MODELS))


def run(read,audit,budget):
    result_path = f"{prior.OUT}/producer.json.gz"
    parent = read(result_path)
    cert = gate(parent,audit)
    views = {v:score_view(read(f"results/E1165/v1/{v}/frame.json.gz"),v,i,parent["views"][v],audit,budget)
             for i,v in enumerate(VIEWS)}
    assert sum(r["generated_lines"] for r in views.values())==2257*39*3
    outcome = {}
    for m in MODELS:
        per = {k:[r["summaries"][m][k]["flag"] for r in views.values()]
               for k in ("concentration","repeats")}
        outcome[m] = dict(joint="WITHIN" if all(x=="WITHIN" for rs in per.values() for x in rs)
                          else "JOINT_NOT_MET",
                          components={k:rs[0] if rs[0]==rs[1] else "MIXED" for k,rs in per.items()})
    return dict(certificate=cert,outcome=outcome,views=views)


def selfcheck(audit):
    table = cumulative({"a":1,"b":3})
    assert [draw(table,u,audit) for u in (0,.249,.25,.99)]==["a","a","b","b"]
    toy = synthetic([True,False,True],0,[(.9,.1,0),(.1,.1,.1),(.9,.9,.1)],table,
                    {"a":cumulative({"b":1})},audit)
    assert toy==dict(EDIT=["b",None,"b"],EXACT=["a",None,"b"],REDRAW=["b",None,"b"])
    result = metrics([("g",["cat","bat",None,None]),("g",["cat","cat","bat"])],audit)
    assert result["groups"]["g"]==dict(pairs=9,substitution=3,repeats=1,pool="12/5",concentration="3/5")


def main(audit,preflight):
    selfcheck(audit)
    reg = base.load(REG)
    allowed = reg["sources"]
    assert allowed==sources() and len(allowed)==3
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    phase = "auditor" if audit else "producer"
    if preflight:
        print(f"{phase}: deterministic draw, mask and exact opportunity fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start = time.monotonic()
    consumed = []
    def budget():
        assert time.monotonic()-start<180
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(p):
                budget()
                assert p in allowed and p not in consumed
                journal.write(json.dumps(dict(path=p,digest=allowed[p]))+"\n")
                journal.flush()
                consumed.append(p)
                return json.loads(archive.read_once(p,allowed[p],cap=4*1024**2))
            result = run(read,audit,budget)
        assert set(consumed)==set(allowed)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"projected family generation")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result))<8*1024**2
        base.write(output,result,True)
        budget()
        summaries = {v:{m:{k:{a:b for a,b in s.items() if a!="values"} for k,s in x.items()}
                        for m,x in r["summaries"].items()} for v,r in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       summaries=summaries,generated_lines=sum(r["generated_lines"] for r in result["views"].values()),
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
