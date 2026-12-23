"""Test stripped-base q counts and side dependence on TRAIN."""
from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1417 as prior, E1420 as qcount, E1425 as mixtures

base, archive, inputs = mixtures.base, mixtures.archive, mixtures.inputs
OUT = "results/E1429"
REG = "data/metadata/E1429_registration.json"
CAP = mixtures.CAP
METRICS = ("pooled_side","lexical_side","attenuation","lexical_reset")


def strip(word):
    q = word.startswith("q")
    spelling = word[1:] if q else word
    forced = not spelling or spelling.startswith("q")
    assert not forced or q
    return spelling,q,forced


def tables(events,audit):
    def counts(rows):
        totals, positives = Counter(),Counter()
        for _,c,word,q in rows:
            keys = (c,(c,word))
            totals.update(keys)
            if q:
                positives.update(keys)
        return totals,positives
    full = counts(events) if audit else None
    out = {}
    for f in range(5):
        if audit:
            held = counts(e for e in events if e[0]["fold"] == f)
            out[f] = tuple(a-b for a,b in zip(full,held,strict=True))
        else:
            out[f] = counts(e for e in events if e[0]["fold"] != f)
    return out


def probabilities(table,cell,word,audit):
    totals,q = table
    ratio = Fraction if audit else lambda a,b:a/b
    b = ratio(2*q[cell]+1,2*totals[cell]+2)
    key = (cell,word)
    return b,(q[key]+8*b)/(totals[key]+8)


def prepare(frame,old,audit):
    data, original = prior.prior.prepare(frame)
    frozen = {r["source_index"]:r for r in old["records"]}
    assert len(frozen) == len(data["records"])
    for r in data["records"]:
        assert r == {k:v for k,v in frozen[r["source_index"]].items() if k != "scores"}
    assert len(original) == old["support"]["targets"]
    words = {r["source_index"]:r["line"].split(" ") for r in frame}
    events, fitting = [],[]
    forced = 0
    for row,i,(previous,_,half),_,observed in original:
        spelling,q,is_forced = strip(words[row["source_index"]][i])
        assert q == observed
        cell = (previous,len(spelling),half)
        event = row,cell,spelling,q
        events.append((event,is_forced))
        if is_forced:
            forced += 1
        else:
            fitting.append(event)
    fits = tables(fitting,audit)
    by_line = defaultdict(list)
    covered = 0
    for (row,cell,spelling,q),is_forced in events:
        table = fits[row["fold"]]
        if is_forced:
            one = Fraction(1) if audit else 1.
            p = one,one
        else:
            covered += table[0][cell,spelling] > 0
            p = probabilities(table,cell,spelling,audit)
        by_line[row["source_index"]].append((*p,q))
    panels = defaultdict(lambda:defaultdict(list))
    for r in data["records"]:
        slots = by_line[r["source_index"]]
        k = sum(q for _,_,q in slots)
        pair = [qcount.likelihoods([s[j] for s in slots],k,audit) for j in (0,1)]
        r.update(scored_slots=len(slots),q_count=k)
        panels[r["group"]][r["page"]].append(pair)
    active_sides,active_groups,additional = 0,set(),0
    for group,sides in panels.items():
        for side in sides.values():
            additional += len(side)-1
            active = [sum(abs(p[i][0]-p[i][1]) > max(p[i])*1e-12 for p in side) for i in (0,1)]
            if min(active) >= 2:
                active_sides += 1
                active_groups.add(group)
    info = dict(lines=len(data["records"]),targets=len(events),forced=forced,covered=covered,
                informative_sides=active_sides,informative_groups=len(active_groups),additional_lines=additional,
                passes=active_sides >= 20 and len(active_groups) >= 15)
    return data | dict(support=info),panels


def score(data,panels,audit,seed):
    groups = {}
    for g,sides in sorted(panels.items()):
        n = sum(len(lines)-1 for lines in sides.values())
        values = []
        for page,lines in sorted(sides.items()):
            b,b_reset = mixtures.side_comparison([p[0] for p in lines],audit)
            a,a_reset = mixtures.side_comparison([p[1] for p in lines],audit)
            pooled,lexical,fit = [inputs.log_ratio(x,y,audit) for x,y in ((b,b_reset),(a,a_reset),(a_reset,b_reset))]
            values.append([pooled,lexical,pooled-lexical,fit])
        if n:
            groups[g] = dict(additional=n,gains=[fsum(r[i] for r in values) for i in range(len(METRICS))])
    assert sum(r["additional"] for r in groups.values()) == data["support"]["additional_lines"]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i,m in enumerate(METRICS):
        ledger = []
        for g,row in groups.items():
            n,value = row["additional"],row["gains"][i]
            ledger.append(dict(group=g,glyphs=n,gain_bits=0. if abs(value) <= n*1e-12 else value))
        summaries[m] = sampler(ledger,seed)["summary"]
    return data | dict(summaries=summaries,groups=groups)


def evaluate(read,phase,audit):
    old = read(f"results/E1416/{phase}.json.gz")
    assert old["outcome"] == "UNRESOLVED"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(inputs.corpus.frame_path(v))
        base.validate_frame(frame,split,folds,base.ALPHABET)
        prepared[v] = prepare(frame,old["views"][v],audit)
    if not all(d["support"]["passes"] for d,_ in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views={v:d for v,(d,_) in prepared.items()})
    views = {v:score(d,p,audit,1429000+i) for i,(v,(d,p)) in enumerate(prepared.items())}
    stats = [d["summaries"] for d in views.values()]

    def passes(m):
        return all(s[m]["mean"] > .01 and s[m]["low"] > 0 for s in stats)

    qualified = passes("lexical_reset")
    return dict(outcome="ATTENUATED" if qualified and passes("attenuation") else
                "QUALIFIED_UNRESOLVED" if qualified else "UNQUALIFIED",
                residual="SIDE_GAIN" if passes("lexical_side") else "UNRESOLVED",views=views)


def selfcheck(audit):
    assert strip("q") == ("",True,True) and strip("qqa") == ("qa",True,True)
    assert strip("qa")[0] == strip("a")[0] == "a"
    assert not strip("qa")[2] and not strip("a")[2]
    cell = ("y",1,False)
    events = [(dict(fold=f),cell,w,q) for f,w,q in ((0,"a",True),(1,"a",False),(1,"b",True))]
    model = tables(events,audit)[0]
    pooled,lexical = probabilities(model,cell,"a",audit)
    assert pooled == .5 and abs(float(lexical)-4/9) < 1e-12
    assert probabilities(model,cell,"z",audit) == (pooled,pooled)
    one = Fraction(1) if audit else 1.
    assert qcount.likelihoods([one],1,audit) == [1,1]
    assert mixtures.side_comparison([[one,one],[one,one]],audit) == (1,1)


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == prior.sources()[phase] and all(base.sha(p) == h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: stripped-length alignment, deterministic cases and off-fold fits verified")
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
            base.near(result,base.readgz(p),"stripped-base q side dependence")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output,result,True)
        summaries = {v:{k:d[k] for k in ("support","summaries") if k in d} for v,d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       residual=result.get("residual"),views=summaries,outputs={output:base.sha(output)},
                       sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']} residual={receipt['residual']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
