"""Measure adjacent recurrence from sealed free-generation outputs."""

from collections import defaultdict
from fractions import Fraction
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1342 as prior
from tools.E1126_model_inputs import seed
from tools.E1209 import equality
from src.statistics.cross_line_collision import envelope

base, archive = prior.base, prior.archive
REG = "data/metadata/E1346_registration.json"
OUT = "results/E1346"
FREEZE = "results/E1126/production_output_freeze.json"
MODELS = ("RESET", "CONTINUOUS")
IDENTITY = ("source_index", "locus", "page", "group", "fold")
METRICS = ("raw", "inventory", "allocation")


def paths():
    return [(v, m, f, i, f"results/E1126/v1/{v}/{m}/fold{f}/cohort_{i}.json.gz")
            for v in base.VIEWS for m in MODELS for f in range(5) for i in range(39)]


def line_counts(line, audit):
    words = line.split(" ")
    assert len(words) >= 3 and all(words)
    tail = words[1:]
    bins = defaultdict(list)
    for w in tail:
        bins[len(w)].append(w)
    ref = {n:equality(bucket,audit) for n,bucket in bins.items()}
    adj = list(zip(tail, tail[1:]))
    p = [ref[len(a)] if len(a)==len(b) else Fraction(0) for a,b in adj]
    return len(adj), sum(len(a)==len(b) for a,b in adj), sum(a==b for a,b in adj), sum(p), sum(0<x<1 for x in p)


def add(groups, group, line, audit):
    total = groups[group]
    counts = line_counts(line, audit)
    for i, value in enumerate((1,*counts)):
        total[i] += value


def finish(groups):
    all_rows = {}
    for g, values in sorted(groups.items()):
        lines, pairs, equal_length, observed, expected, mutable = values
        assert lines and pairs >= lines and 0<=observed<=equal_length<=pairs
        expected = Fraction(expected)
        all_rows[g] = dict(lines=lines,pairs=pairs,equal_length=equal_length,observed=observed,
                           expected=str(expected),mutable=mutable)
    n = len(all_rows)
    raw = fsum(1000*r["observed"]/r["pairs"] for r in all_rows.values())/n
    inventory = fsum(float(1000*Fraction(r["expected"])/r["pairs"]) for r in all_rows.values())/n
    return dict(groups=all_rows,raw=raw,inventory=inventory,allocation=raw-inventory)


def compare(observed, cohorts):
    results = {}
    for key in METRICS:
        r = envelope(observed[key], [c[key] for c in cohorts])
        x, lo, hi, med = [r[k] for k in ("observed","low","high","median")]
        r["flag"] = ("UNDER" if x>hi and x-med>1 else
                     "OVER" if x<lo and med-x>1 else "NOT_FLAGGED")
        r["inside_and_within_margin"] = lo<=x<=hi and abs(x-med)<=1
        results[key] = r
    return results


def decide(comparisons):
    def flags(key, flag):
        return all(c[key]["flag"]==flag for c in comparisons)
    def matched(key):
        return all(c[key]["inside_and_within_margin"] for c in comparisons)
    if flags("raw","UNDER"):
        if flags("inventory","UNDER") and matched("allocation"):
            return "INVENTORY_LINKED_UNDERPRODUCTION"
        if flags("allocation","UNDER") and matched("inventory"):
            return "ALLOCATION_LINKED_UNDERPRODUCTION"
        return "RAW_UNDERPRODUCTION_MIXED_DECOMPOSITION"
    if flags("raw","OVER"):
        return "RAW_OVERPRODUCTION"
    return "NO_COMMON_RAW_FLAG"


def append_packet(packet, v, m, f, i, target, groups, audit):
    expected_seed = seed(base.VIEWS.index(v), MODELS.index(m), f, i)
    assert [packet[k] for k in ("configuration","model","fold","rep","seed")]==[v,m,f,i,expected_seed]
    assert len(packet["records"]) == packet["accepted"] == len(target)
    rejects = 0
    for r in packet["records"]:
        assert tuple(r[k] for k in IDENTITY)==target[r["source_index"]]
        attempts = r["attempts"]
        assert attempts and all(len(x.split(" "))<3 and all(x.split(" ")) for x in attempts[:-1])
        rejects += len(attempts)-1
        add(groups, r["group"], attempts[-1], audit)
    assert len({r["source_index"] for r in packet["records"]})==len(target)
    assert rejects==packet["rejected"]
    return rejects


def run(audit, read, budget):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    observed, targets = {}, {}
    for v in base.VIEWS:
        path = f"results/E1165/v1/{v}/frame.json.gz"
        frame = read(path)
        base.validate_frame(frame, split, folds, base.ALPHABET)
        groups = defaultdict(lambda: [0]*6)
        for r in frame:
            add(groups, r["group"], r["line"], audit)
            f = r["fold"]
            targets.setdefault((v,f), {})[r["source_index"]] = tuple(r[k] for k in IDENTITY)
        assert len(frame)==(682 if v==base.VIEWS[0] else 1575)
        observed[v] = finish(groups)
    generated = {(v,m,i):defaultdict(lambda: [0]*6) for v in base.VIEWS for m in MODELS for i in range(39)}
    accepted = rejected = 0
    for v,m,f,i,path in paths():
        budget()
        packet = read(path)
        rejected += append_packet(packet,v,m,f,i,targets[v,f],generated[v,m,i],audit)
        accepted += packet["accepted"]
    assert (accepted,rejected)==(176046,46335)
    cohorts = {v:{m:[finish(generated[v,m,i]) for i in range(39)] for m in MODELS} for v in base.VIEWS}
    for v in base.VIEWS:
        expected = {g:r["lines"] for g,r in observed[v]["groups"].items()}
        assert all({g:r["lines"] for g,r in c["groups"].items()}==expected for m in MODELS for c in cohorts[v][m])
    summaries = {v:{m:compare(observed[v],cohorts[v][m]) for m in MODELS} for v in base.VIEWS}
    outcome = {m:decide([summaries[v][m] for v in base.VIEWS]) for m in MODELS}
    return dict(outcome=outcome,summaries=summaries,cohorts=cohorts,observed=observed,
                accepted=accepted,rejected=rejected)


def main(audit, preflight):
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    for path,digest in reg["bindings"].items():
        assert base.sha(path)==digest
    sources = dict(base.SOURCES)
    old = base.load(FREEZE)["bindings"]
    assert len(paths())==780
    sources.update({p:old[p] for *_,p in paths()})
    assert sources==reg["sources"] and len(sources)==782
    assert reg["passes_per_file"]==dict(producer=1,auditor=1)
    if preflight:
        print(f"{phase}: exact 782-frame/checkpoint inventory bound")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=len(sources),one_pass_each=True))
    start = time.monotonic()
    consumed,outputs = [],{}
    def budget():
        assert time.monotonic()-start<300
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf-8") as journal:
            def read(path):
                budget()
                assert path in sources and path not in consumed
                journal.write(json.dumps(dict(path=path,digest=sources[path]))+"\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path,sources[path]))
            result = run(audit,read,budget)
        assert set(consumed)==set(sources)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"free adjacent repeat decomposition")
        output = f"{OUT}/{phase}.json.gz"
        base.write(output,result,True)
        outputs[output] = base.sha(output)
        budget()
        assert (ROOT/output).stat().st_size<=32*1024**2
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       accepted=result["accepted"],rejected=result["rejected"],outputs=outputs,
                       sources_consumed=len(consumed),seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as e:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(e).__name__,
                   error=str(e),sources_consumed=len(consumed),outputs=outputs,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
