"""Decompose the archived free-line repeat gap by inventory scope."""

from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1346 as prior

base, archive = prior.base, prior.archive
paths, FREEZE = prior.paths, prior.FREEZE
OUT = "results/E1347"
REG = "data/metadata/E1347_registration.json"
OLD = "results/E1346/producer.json.gz"
METRICS = ("inventory", "group_pool", "line_concentration")


def group_data():
    return dict(line=[0]*6, pool=defaultdict(Counter), edges=Counter())


def add(groups, group, line, audit):
    r = groups[group]
    counts = prior.line_counts(line,audit)
    for i, value in enumerate((1,*counts)):
        r["line"][i] += value
    tail = line.split(" ")[1:]
    for word in tail:
        r["pool"][len(word)][word] += 1
    r["edges"].update(len(a) for a,b in zip(tail,tail[1:]) if len(a)==len(b))


def match_probability(c, audit):
    n = c.total()
    if n < 2:
        return Fraction(0)
    if audit:
        equal = sum(k*(k-1)//2 for k in c.values())
        return Fraction(equal,n*(n-1)//2)
    return Fraction(sum(k*k for k in c.values())-n,n*(n-1))


def finish(groups, old, audit):
    by_group = {}
    for g,r in sorted(groups.items()):
        lines, pairs, equal, seen, local, mutable = r["line"]
        assert old["groups"][g]==dict(lines=lines,pairs=pairs,equal_length=equal,
                                     observed=seen,expected=str(local),mutable=mutable)
        assert r["edges"].total()==equal
        lengths = {str(length):dict(words=c.total(), edges=r["edges"][length],
                                    p=str(match_probability(c,audit)))
                   for length,c in sorted(r["pool"].items())}
        expected = sum(Fraction(x["p"])*x["edges"] for x in lengths.values())
        by_group[g] = dict(pairs=pairs, length_bins=lengths, group_pool=str(Fraction(expected)),
                           concentration=str(Fraction(local-expected)))
    n = len(by_group)
    pool = fsum(float(1000*Fraction(r["group_pool"])/r["pairs"]) for r in by_group.values())/n
    concentration = fsum(float(1000*Fraction(r["concentration"])/r["pairs"]) for r in by_group.values())/n
    assert abs(pool+concentration-old["inventory"])<1e-10
    return dict(groups=by_group,inventory=old["inventory"],group_pool=pool,line_concentration=concentration)


def factor_split(a, b):
    left, right = a["length_bins"], b["length_bins"]
    vocab = geometry = other = Fraction(0)
    empty = dict(words=0,edges=0,p="0")
    for k in set(left)|set(right):
        x,y = left.get(k,empty),right.get(k,empty)
        ax,ay = Fraction(x["edges"],a["pairs"]),Fraction(y["edges"],b["pairs"])
        px,py = Fraction(x["p"]),Fraction(y["p"])
        if min(x["words"],y["words"])<2:
            other += ax*px-ay*py
        else:
            vocab += (ax+ay)*(px-py)/2
            geometry += (px+py)*(ax-ay)/2
    assert vocab+geometry+other==Fraction(a["group_pool"])/a["pairs"]-Fraction(b["group_pool"])/b["pairs"]
    return vocab,geometry,other


def components(obs, cohort):
    assert set(obs["groups"])==set(cohort["groups"])
    values = [factor_split(x,cohort["groups"][g]) for g,x in obs["groups"].items()]
    parts = {k:float(1000*sum(items)/len(values))
             for k,items in zip(("vocabulary","length_geometry","nonoverlap"),zip(*values,strict=True),strict=True)}
    assert abs(fsum(parts.values())-(obs["group_pool"]-cohort["group_pool"]))<1e-10
    return parts


def compare(obs, cohorts):
    r = {}
    for k in METRICS:
        e = prior.envelope(obs[k],[c[k] for c in cohorts])
        x,low,high,median = [e[n] for n in ("observed","low","high","median")]
        e["flag"] = "UNDER" if x>high and x-median>1 else ("OVER" if x<low and median-x>1 else "NOT_FLAGGED")
        e["within"] = low<=x<=high and abs(x-median)<=1
        r[k] = e
    return r


def decide(cs):
    def under(k):
        return all(c[k]["flag"]=="UNDER" for c in cs)
    def within(k):
        return all(c[k]["within"] for c in cs)
    if not under("inventory"):
        return "LINE_INVENTORY_GATE_MISSED"
    if under("group_pool") and under("line_concentration"):
        return "BOTH_INVENTORY_DEFICITS"
    if under("group_pool") and within("line_concentration"):
        return "GROUP_POOL_LINKED_UNDERPRODUCTION"
    if under("line_concentration") and within("group_pool"):
        return "LINE_CONCENTRATION_LINKED_UNDERPRODUCTION"
    return "MIXED_INVENTORY_DECOMPOSITION"


def append_packet(packet, v, m, f, i, target, groups, audit):
    expected_seed = prior.seed(base.VIEWS.index(v),prior.MODELS.index(m),f,i)
    assert [packet[k] for k in ("configuration","model","fold","rep","seed")]==[v,m,f,i,expected_seed]
    assert len(packet["records"])==packet["accepted"]==len(target)
    assert {r["source_index"] for r in packet["records"]}==set(target)
    rejected = 0
    for r in packet["records"]:
        assert tuple(r[k] for k in prior.IDENTITY)==target[r["source_index"]]
        attempts = r["attempts"]
        assert attempts and all(len(x.split(" "))<3 and all(x.split(" ")) for x in attempts[:-1])
        rejected += len(attempts)-1
        add(groups,r["group"],attempts[-1],audit)
    assert rejected==packet["rejected"]
    return rejected


def run(audit, read, budget):
    old = read(OLD)
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    observed, targets = {}, {}
    for v in base.VIEWS:
        frame = read(f"results/E1165/v1/{v}/frame.json.gz")
        base.validate_frame(frame,split,folds,base.ALPHABET)
        groups = defaultdict(group_data)
        for r in frame:
            add(groups,r["group"],r["line"],audit)
            targets.setdefault((v,r["fold"]),{})[r["source_index"]] = tuple(r[k] for k in prior.IDENTITY)
        assert set(groups)==set(old["observed"][v]["groups"])
        observed[v] = finish(groups,old["observed"][v],audit)
    generated = {(v,m,i):defaultdict(group_data) for v in base.VIEWS for m in prior.MODELS for i in range(39)}
    accepted = rejected = 0
    for v,m,f,i,path in paths():
        budget()
        packet = read(path)
        rejected += append_packet(packet,v,m,f,i,targets[v,f],generated[v,m,i],audit)
        accepted += packet["accepted"]
    assert (accepted,rejected)==(176046,46335)
    cohorts, summaries, decompositions = {},{},{}
    for v in base.VIEWS:
        cohorts[v],summaries[v],decompositions[v] = {},{},{}
        for m in prior.MODELS:
            results = []
            for i in range(39):
                budget()
                groups = generated.pop((v,m,i))
                sealed = old["cohorts"][v][m][i]
                assert set(groups)==set(sealed["groups"])
                results.append(finish(groups,sealed,audit))
            cohorts[v][m] = results
            summaries[v][m] = compare(observed[v],results)
            decompositions[v][m] = [components(observed[v],c) for c in results]
    outcome = {m:decide([summaries[v][m] for v in base.VIEWS]) for m in prior.MODELS}
    return dict(outcome=outcome,summaries=summaries,decompositions=decompositions,cohorts=cohorts,
                observed=observed,accepted=accepted,rejected=rejected)


def main(audit, preflight):
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    for path,digest in reg["bindings"].items():
        assert base.sha(path)==digest
    sources = dict(base.SOURCES)
    old = base.load(FREEZE)["bindings"]
    assert len(paths())==780
    sources.update({p:old[p] for *_,p in paths()})
    sources[OLD] = base.load("data/metadata/E1346_exposure_and_closure.json")["files"][OLD]
    assert sources==reg["sources"] and len(sources)==783
    assert reg["passes_per_file"]==dict(producer=1,auditor=1)
    if preflight:
        print(f"{phase}: exact 783-input inventory bound")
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
            base.near(result,base.readgz(p),"group inventory decomposition")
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
