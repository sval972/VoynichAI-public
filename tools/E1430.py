"""Test side-level q dependence between disjoint base and line panels."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from math import fsum, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1416 as slots, E1429 as previous

base, archive, inputs = previous.base, previous.archive, previous.inputs
OUT = "results/E1430"
REG = "data/metadata/E1430_registration.json"
CAP = previous.CAP


def sources():
    seal = base.load("data/metadata/E1429_exposure_and_closure.json")
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {p:inputs.sources() | seal[p]["outputs"] for p in ("producer","auditor")}


def assign(namespace,value):
    return sha256(f"{namespace}:{value}".encode("ascii")).digest()[0] & 1


def panel_mass(pairs):
    return [prod(p[j] for p in pairs) for j in (0,1)]


def prepare(frame,old,audit):
    data,original = slots.prepare(frame)
    frozen = {r["source_index"]:r for r in old["records"]}
    assert len(frozen) == len(data["records"])
    for r in data["records"]:
        sid = r["source_index"]
        assert r == {k:v for k,v in frozen[sid].items() if k not in ("scored_slots","q_count")}
        r["panel"] = assign("line",sid)
    words = {r["source_index"]:r["line"].split(" ") for r in frame}
    all_events,fit_events = [],[]
    for r,i,(previous_glyph,_,late),_,observed in original:
        spelling,q,forced = previous.strip(words[r["source_index"]][i])
        assert q == observed
        cell = (previous_glyph,len(spelling),late)
        event = r,cell,spelling,q
        all_events.append((event,forced,i))
        if not forced:
            fit_events.append(event)
    fitted = previous.tables(fit_events,audit)
    by_line = defaultdict(list)
    discarded = 0
    for (r,cell,spelling,q),forced,i in all_events:
        if r["panel"] != assign("base",spelling):
            discarded += 1
            continue
        if forced:
            p = Fraction(1) if audit else 1.
        else:
            p = previous.probabilities(fitted[r["fold"]],cell,spelling,audit)[1]
        by_line[r["source_index"]].append((i,p,q))
    sides = defaultdict(lambda:[[],[]])
    selected = 0
    for r in data["records"]:
        sid = r["source_index"]
        chosen = by_line[sid]
        count = sum(q for _,_,q in chosen)
        r.update(selected_indices=[i for i,_,_ in chosen],selected_q=count)
        selected += len(chosen)
        side = sides[r["group"],r["page"]]
        if chosen:
            pair = previous.qcount.likelihoods([p for _,p,_ in chosen],count,audit)
            side[r["panel"]].append(pair)
    assert selected+discarded == len(original) == old["support"]["targets"]
    paired = {(g,p):rows for (g,p),rows in sides.items() if all(rows)}
    active = [(g,p) for (g,p),rows in paired.items()
              if all(any(abs(a-b)>max(a,b)*1e-12 for a,b in panel) for panel in rows)]
    n_groups = len({g for g,_ in active})
    support = dict(lines=len(data["records"]),original_targets=len(original),selected_targets=selected,
                   discarded_targets=discarded,sides=len(sides),scored_sides=len(paired),
                   informative_sides=len(active),informative_groups=n_groups,
                   passes=len(active)>=20 and n_groups>=15)
    return data | dict(support=support),paired


def score(data,paired,audit,seed):
    groups = defaultdict(list)
    scores = []
    for (g,page),panels in sorted(paired.items()):
        parts = [panel_mass(rows) for rows in panels]
        shared,independent = previous.mixtures.side_comparison(parts,audit)
        gain = inputs.log_ratio(shared,independent,audit)
        groups[g].append(gain)
        scores.append(dict(group=g,page=page,panels=list(map(len,panels)),gain=gain))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    ledger = [dict(group=g,glyphs=len(rows),gain_bits=slots.group_total(rows)) for g,rows in sorted(groups.items())]
    assert sum(r["glyphs"] for r in ledger) == data["support"]["scored_sides"]
    return data | dict(side_scores=scores,group_scores=ledger,summary=sampler(ledger,seed)["summary"])


def decision(stats):
    if all(s["mean"] > .01 and s["low"] > 0 for s in stats):
        return "CROSS_PANEL_GAIN"
    if all(s["mean"] < -.01 and s["high"] < 0 for s in stats):
        return "INDEPENDENT_GAIN"
    if all(s["low"] >= -.01 and s["high"] <= .01 for s in stats):
        return "SMALL_GAP"
    return "UNRESOLVED"


def evaluate(read,phase,audit):
    old = read(f"results/E1429/{phase}.json.gz")
    assert old["outcome"] == "QUALIFIED_UNRESOLVED" and old["residual"] == "SIDE_GAIN"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(inputs.corpus.frame_path(v))
        base.validate_frame(frame,split,folds,base.ALPHABET)
        prepared[v] = prepare(frame,old["views"][v],audit)
    if not all(d["support"]["passes"] for d,_ in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views={v:d for v,(d,_) in prepared.items()})
    views = {v:score(d,p,audit,1430000+i) for i,(v,(d,p)) in enumerate(prepared.items())}
    return dict(outcome=decision([d["summary"] for d in views.values()]),views=views)


def selfcheck(audit):
    for w in ("a","qo","qoty"):
        stripped = previous.strip(w)[0]
        assert assign("base",stripped) == assign("base",previous.strip("q"+stripped)[0])
    words = [next(w for w in "abcdefg" if assign("base",w)==p) for p in (0,1)]
    ids = [next(i for i in range(100) if assign("line",i)==p) for p in (0,1)]
    frame = [dict(source_index=i,locus=f"l{i}",page="p",group="g",fold=0,line=f"x x x q{w} z")
             for i,w in zip(ids,words,strict=True)]
    data,events = slots.prepare(frame)
    prepared,paired = prepare(frame,data | dict(support=dict(targets=len(events))),audit)
    assert prepared["support"]["selected_targets"] == 2 and len(paired) == 1
    assert len(set(words)) == len(set(ids)) == 2
    a = Fraction(1,4) if audit else .25
    cases = [[a,1-a],[1-a,a]]
    assert all(previous.mixtures.side_comparison([p],audit)[0] == previous.mixtures.side_comparison([p],audit)[1]
               for p in cases)
    for p in cases:
        marginal = sum(previous.mixtures.side_comparison([p,q],audit)[0] for q in cases)
        assert abs(float(marginal)-.5) < 1e-12


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: disjoint assignment, matched marginals and support verified")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start,consumed = time.monotonic(),[]
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=path,digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path,allowed[path],cap=CAP))
            result = evaluate(read,phase,audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p:base.sha(p)}
            base.near(result,base.readgz(p),"disjoint q side panels")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output,result,True)
        summaries = {v:{k:d[k] for k in ("support","summary") if k in d} for v,d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],views=summaries,
                       outputs={output:base.sha(output)},sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
