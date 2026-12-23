"""Separate fixed-length word-count errors from generated line extent."""

from collections import defaultdict
from fractions import Fraction
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1346 as prior

base,archive = prior.base,prior.archive
paths,FREEZE = prior.paths,prior.FREEZE
VIEWS,MODELS = base.VIEWS,prior.MODELS
REG = "data/metadata/E1357_registration.json"
OUT = "results/E1357"


def add(groups,group,line,audit):
    words = line.split(" ")
    assert len(words)>=3 and all(words)
    length = sum(map(len,words)) if audit else len(line)-line.count(" ")
    row = groups[group][length]
    row[0] += 1
    row[1] += len(words)


def decomposition(actual,generated,audit):
    n = sum(x[0] for x in actual.values())
    m = sum(x[0] for x in generated.values())
    assert m==39*n
    keys = sorted(k for k in actual if generated.get(k,[0])[0]>=5)
    obs = sum(actual[k][0] for k in keys)
    gen = sum(generated[k][0] for k in keys)
    raw = Fraction(sum(x[1] for x in generated.values()),m)-Fraction(sum(x[1] for x in actual.values()),n)
    within = geometry = shift = Fraction()
    for k in keys:
        nx,kx = actual[k]
        ny,ky = generated[k]
        fx,fy = Fraction(nx,n),Fraction(ny,m)
        ax,ay = Fraction(kx,nx),Fraction(ky,ny)
        within += (fx+fy)*(ay-ax)/2
        geometry += (ax+ay)*(fy-fx)/2
        shift += nx*(ay-ax)
    nonoverlap = Fraction(sum(x[1] for k,x in generated.items() if k not in keys),m)-Fraction(
        sum(x[1] for k,x in actual.items() if k not in keys),n)
    assert raw==within+geometry+nonoverlap
    if audit:
        alternative = sum((Fraction(generated[k][1],generated[k][0])*actual[k][0]-actual[k][1]
                           for k in keys),Fraction())
        assert shift==alternative
    return dict(lines=n,generated_lines=m,matched_lines=obs,matched_generated=gen,
                cells=len(keys),conditional=str(shift/obs) if obs else None,
                raw=str(raw),fixed_length=str(within),length_distribution=str(geometry),nonoverlap=str(nonoverlap))


def table():
    return defaultdict(lambda:defaultdict(lambda:[0,0]))


def append_packet(packet,v,m,f,i,target,groups,audit):
    assert tuple(packet[k] for k in ("configuration","model","fold","rep","seed"))==(
        v,m,f,i,prior.seed(VIEWS.index(v),MODELS.index(m),f,i))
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


def decide(summary):
    if not summary:
        return {}
    results = {}
    for m in MODELS:
        s = [summary[v][m] for v in VIEWS]
        if all(r["mean"]>.10 and r["low"]>0 for r in s):
            results[m] = "CONDITIONAL_WORD_COUNT_EXCESS"
        elif all(r["low"]>=-.10 and r["high"]<=.10 for r in s):
            results[m] = "MATCHED_LENGTH_WITHIN_ZERO_MARGIN"
        else:
            results[m] = "UNRESOLVED"
    return results


def run(audit,read,budget):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    observed,targets = {},{}
    for v in VIEWS:
        frame = read(f"results/E1165/v1/{v}/frame.json.gz")
        base.validate_frame(frame,split,folds,base.ALPHABET)
        observed[v] = table()
        assert len(frame)==(682 if v==VIEWS[0] else 1575)
        for r in frame:
            add(observed[v],r["group"],r["line"],audit)
            targets.setdefault((v,r["fold"]),{})[r["source_index"]] = tuple(r[k] for k in prior.IDENTITY)
    generated = {(v,m):table() for v in VIEWS for m in MODELS}
    accepted = rejected = 0
    for v,m,f,i,p in paths():
        budget()
        packet = read(p)
        rejected += append_packet(packet,v,m,f,i,targets[v,f],generated[v,m],audit)
        accepted += packet["accepted"]
    assert (accepted,rejected)==(176046,46335)
    numeric,admitted,support = {},{},{}
    for v in VIEWS:
        numeric[v] = {}
        for m in MODELS:
            assert set(observed[v])==set(generated[v,m])
            numeric[v][m] = {g:decomposition(r,generated[v,m][g],audit) for g,r in sorted(observed[v].items())}
        admitted[v] = [g for g in sorted(observed[v]) if all(
            2*numeric[v][m][g]["matched_lines"]>=numeric[v][m][g]["lines"] for m in MODELS)]
        support[v] = dict(groups=len(observed[v]),common_groups=len(admitted[v]),models={})
        for m in MODELS:
            rr = numeric[v][m].values()
            n = sum(r["lines"] for r in rr)
            matched = sum(r["matched_lines"] for r in rr)
            support[v]["models"][m] = dict(lines=n,matched=matched,matched_generated=sum(r["matched_generated"] for r in rr),
                                          passes=10*matched>=7*n)
        support[v]["passes"] = len(admitted[v])>=25 and all(r["passes"] for r in support[v]["models"].values())
    estimates,decomposed,draws = {},{},{}
    ready = all(r["passes"] for r in support.values())
    if ready:
        sampler = base.reference_bootstrap if audit else base.bootstrap
        for i,v in enumerate(VIEWS):
            estimates[v],decomposed[v],draws[v] = {},{},{}
            for m in MODELS:
                rr = numeric[v][m]
                rows = [dict(group=g,glyphs=1,gain_bits=float(Fraction(rr[g]["conditional"]))) for g in admitted[v]]
                d = sampler(rows,1357000+i)
                draws[v][m] = d
                estimates[v][m] = d["summary"]
                decomposed[v][m] = {k:fsum(float(Fraction(r[k])) for r in rr.values())/len(rr)
                                    for k in ("raw","fixed_length","length_distribution","nonoverlap")}
    return dict(outcome=decide(estimates) if ready else "UNASSESSABLE_LENGTH_OVERLAP",
                summaries=estimates,full_gap=decomposed,draws=draws,admitted=admitted,support=support,
                numeric=numeric if ready else {},
                observed_bins={v:encode_bins(r) for v,r in observed.items()},
                generated_bins={v:{m:encode_bins(generated[v,m]) for m in MODELS} for v in VIEWS},
                accepted=accepted,rejected=rejected)


def encode_bins(groups):
    return {g:{str(length):counts for length,counts in bins.items()} for g,bins in groups.items()}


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
            base.near(result,base.readgz(p),"word count at exact length")
        output = f"{OUT}/{phase}.json.gz"
        base.write(output,result,True)
        outputs[output] = base.sha(output)
        budget()
        assert (ROOT/output).stat().st_size<=32*1024**2
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       accepted=result["accepted"],rejected=result["rejected"],support=result["support"],outputs=outputs,
                       sources_consumed=len(consumed),seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as e:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(e).__name__,
                   error=str(e),sources_consumed=len(consumed),outputs=outputs,remaining_passes_retired=True))
        raise


if __name__=="__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
