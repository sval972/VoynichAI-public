"""Test the archived local-composition reference on line concentration."""

from collections import defaultdict
from fractions import Fraction
import json
from math import comb, fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1173 as old, E1350 as reference
from src.statistics.cross_line_collision import envelope

base, archive = reference.base, reference.archive
VIEWS = reference.reuse.VIEWS
REG = "data/metadata/E1354_registration.json"
OUT = "results/E1354"
def cohort(lines,audit,budget):
    cells, all_pairs = reference.select(lines,audit,budget)
    groups = defaultdict(lambda:[0,0,0,Fraction(),0])
    for r in lines:
        g = groups[r["group"]]
        g[0] += 1
        g[1] += comb(len(r["words"]),2)
    for rows in cells.values():
        for g,n,k,p in rows:
            a = groups[g]
            a[2] += k
            a[3] += n*p
            a[4] += n
    assert sum(q[1] for q in groups.values())==all_pairs
    out = {}
    for g,(n,opportunities,seen,expected,same) in sorted(groups.items()):
        assert 0<=seen<=same<=opportunities and opportunities>=n
        out[g] = dict(lines=n,pairs=opportunities,same_length=same,observed=seen,expected=str(expected),
                      residual=str(1000*(seen-expected)/opportunities))
    return dict(groups=out,observed=fsum(1000*r["observed"]/r["pairs"] for r in out.values())/len(out),
                expected=fsum(float(1000*Fraction(r["expected"])/r["pairs"]) for r in out.values())/len(out),
                residual=fsum(float(Fraction(r["residual"])) for r in out.values())/len(out))


def check_support(observed,cohorts):
    assert len(cohorts)==39
    original = observed["groups"]
    mutable, pairs = 0,0
    for g,r in original.items():
        group = [c["groups"][g] for c in cohorts]
        assert all(x["lines"]==r["lines"] and x["pairs"]==r["pairs"] for x in group)
        if len({x["residual"] for x in group})>1:
            mutable += 1
            pairs += r["pairs"]
    return dict(groups=len(original),mutable_groups=mutable,pairs_in_mutable_groups=pairs,
                total_pairs=sum(r["pairs"] for r in original.values()),passes=mutable>=10 and pairs>=1000)


def compare(observed,cohorts):
    return {k:envelope(observed[k],[c[k] for c in cohorts]) for k in ("observed","expected","residual")}


def decide(support,summaries):
    if not all(r["passes"] for r in support.values()):
        return "UNASSESSABLE_CONDITIONAL_CONCENTRATION"
    rs = [s["residual"] for s in summaries.values()]
    if not all(r["observed"]>1 for r in rs):
        return "OBSERVED_CONCENTRATION_GATE_MISSED"
    if all(r["observed"]>r["high"] and r["observed"]-r["median"]>1 for r in rs):
        return "CONDITIONAL_CONCENTRATION_UNDERPRODUCED"
    if all(r["observed"]<r["low"] and r["median"]-r["observed"]>1 for r in rs):
        return "CONDITIONAL_CONCENTRATION_OVERPRODUCED"
    if all(r["low"]<=r["observed"]<=r["high"] and abs(r["observed"]-r["median"])<=1 for r in rs):
        return "CONCENTRATION_WITHIN_CONDITIONAL_REFERENCE"
    return "UNRESOLVED"


def run(audit,read,budget):
    split = base.load("data/metadata/folio_split.json")
    observations, results, identity, support = {},{},{},{}
    total_lines = 0
    for i,v in enumerate(VIEWS):
        frame = read(f"results/E1165/v1/{v}/frame.json.gz")
        ids = {}
        for r in frame:
            original = old.u.admit(r,split)
            assert r["source_index"] not in ids
            ids[r["source_index"]] = original,r["line"]
        assert (len(ids),len({a["group"] for a,_ in ids.values()}))==((682,43) if i==0 else (1575,45))
        identity[v] = [a for a,_ in ids.values()]
        observations[v] = cohort([dict(group=a["group"],words=old.u.words(line)[1:])
                                  for a,line in ids.values()],audit,budget)
        samples = [[] for _ in range(39)]
        for f in range(5):
            expected = {j for j,(x,_) in ids.items() if x["fold"]==f}
            for k in range(39):
                packet = read(f"results/E1137/v1/{v}/fold{f}/cohort_{k}.json.gz")
                assert tuple(packet[x] for x in ("configuration","fold","rep","seed","conditional_local_composition"))==(
                    v,f,k,1137000+1000000*i+1000*f+k,True)
                seen = set()
                for row in packet["records"]:
                    j = row["source_index"]
                    assert j in expected and j not in seen
                    seen.add(j)
                    identity_record,line = ids[j]
                    assert all(row[x]==y for x,y in identity_record.items())
                    assert old.u.validate(line,row["line"],audit)
                    samples[k].append(dict(group=row["group"],words=old.u.words(row["line"])[1:]))
                assert seen==expected
                total_lines += len(seen)
        results[v] = [cohort(rows,audit,budget) for rows in samples]
        support[v] = check_support(observations[v],results[v])
    assert total_lines==88023
    ready = all(r["passes"] for r in support.values())
    summaries = {v:compare(observations[v],results[v]) for v in VIEWS} if ready else {}
    return dict(outcome=decide(support,summaries),summaries=summaries,support=support,
                cohorts=results if ready else {},observed=observations if ready else {},
                identity=identity,surrogate_lines=total_lines)


def main(audit,preflight):
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    sources = reg["sources"]
    old.sources_valid(sources)
    assert sources==base.load(old.LIST)["sources"]
    assert reg["passes_per_file"]==dict(producer=1,auditor=1)
    for p,h in reg["bindings"].items():
        assert p not in sources and base.sha(p)==h
    if preflight:
        print(f"{phase}: exact two TRAIN frames and 390 sealed cohorts bound")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=len(sources),one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [],{}
    def budget():
        assert time.monotonic()-start<300
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(p):
                budget()
                assert p in sources and p not in consumed
                journal.write(json.dumps(dict(path=p,digest=sources[p]))+"\n")
                journal.flush()
                consumed.append(p)
                return json.loads(archive.read_once(p,sources[p]))
            result = run(audit,read,budget)
        assert set(consumed)==set(sources)
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"]=="COMPLETE" and receipt["outputs"]=={p:base.sha(p)}
            base.near(result,base.readgz(p),"conditional line concentration")
        output = f"{OUT}/{phase}.json.gz"
        base.write(output,result,True)
        outputs[output] = base.sha(output)
        budget()
        assert (ROOT/output).stat().st_size<=32*1024**2
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       support=result["support"],surrogate_lines=result["surrogate_lines"],outputs=outputs,
                       sources_consumed=len(consumed),seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),outputs=outputs,sources_consumed=len(consumed),remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
