"""Measure the Currier B junction premium at equal donor event counts."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from heapq import nsmallest
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1387 as prior

base, archive = prior.base, prior.archive
OUT = "results/E1388"
REG = "data/metadata/E1388_registration.json"
CLOSURE = "data/metadata/E1387_exposure_and_closure.json"
ROLES = ("SECOND", "INTERIOR", "LAST")
METRICS = ("full", "balanced", "b_thinning", "a_thinning")
REPLICATES = 32


def sources():
    record = base.load(CLOSURE)
    assert record["closed"] and record["auditor"]["status"] == "AUDIT_PASS"
    return {phase: record[phase]["outputs"] for phase in ("producer", "auditor")}


def inventory(view):
    identities = {r["source_index"]: r for r in view["identities"]}
    assert len(identities) == len(view["identities"])
    events, by_line = [], defaultdict(dict)

    def add(row, raw):
        sid, idx, x, y = raw
        identity = identities[sid]
        keys = ("group", "fold", "label")
        assert tuple(row[k] for k in keys) == tuple(identity[k] for k in keys)
        assert idx > 0 and idx not in by_line[sid] and x in base.ALPHABET and y in base.ALPHABET
        role = row["role"]
        by_line[sid][idx] = role
        events.append((sid,idx,row["group"],row["fold"],row["label"],role,x,y))

    for r in view["ledger"]:
        assert prior.choice_status(r["left"],r["right"]) == r["status"]
        add(r,r["left"])
        add(r,r["right"])
    for r in view["unpaired"]:
        add(r,r["event"])
    assert set(by_line) == identities.keys() and len(events) == view["support"]["events"]
    for entries in by_line.values():
        assert set(entries) == set(range(1,len(entries)+1)) and len(entries) >= 2
        assert entries[1] == "SECOND" and entries[len(entries)] == "LAST"
        assert all(entries[i] == "INTERIOR" for i in range(2,len(entries)))
    return events


def fit_pools(events, folds):
    return {f: {(label,role): [e for e in events if e[3] != f and e[4:6] == (label,role)]
                for label in prior.LABELS for role in ROLES} for f in folds}


def select(events, n, view, fold, replicate, audit):
    def key(e):
        sid,idx = e[:2]
        digest = sha256(f"E1388|{replicate}|{view}|{fold}|{sid}|{idx}".encode("ascii")).digest()
        return digest, sid, idx

    picked = nsmallest(n,events,key=key) if audit else sorted(events,key=key)[:n]
    assert len(picked) == n and len({e[:2] for e in picked}) == n and all(e[3] != fold for e in picked)
    return picked


def count(events):
    return Counter(e[4:] for e in events)


def balanced_tables(pools, budgets, view, replicate, audit):
    tables, seals = {}, {}
    for f,cells in pools.items():
        picked = {key: select(events,budgets[str(f)][key[1]],view,f,replicate,audit) for key,events in cells.items()}
        tables[f] = count(e for cell in picked.values() for e in cell)
        seals[str(f)] = {label+"/"+role: sha256(json.dumps(sorted(e[:2] for e in events),
                                separators=(",",":")).encode("ascii")).hexdigest()
                         for (label,role),events in sorted(picked.items())}
    return tables,seals


def prepare(view, audit):
    assert view["support"]["passes"]
    events = inventory(view)
    pairs = [p for p in view["ledger"] if p["label"] == "B" and p["status"] == "NON_QY"]
    scored = [p for p in view["scored"]["B"] if p["status"] == "NON_QY"]
    assert pairs == [{k:x for k,x in p.items() if k not in ("own_p","other_p")} for p in scored]
    assert prior.tally(pairs) == view["support"]["cohorts"]["B"]["non_qy"]
    folds = sorted({p["fold"] for p in scored})
    pools = fit_pools(events,folds)
    full = prior.fitted_tables([(g,f,label,role,x,y) for _,_,g,f,label,role,x,y in events],folds,audit)
    for f,table in full.items():
        assert [[*key,n] for key,n in sorted(table.items())] == view["fits"][str(f)]
    budgets = {str(f): {r:min(len(cells[label,r]) for label in prior.LABELS) for r in ROLES}
               for f,cells in pools.items()}
    support = dict(choices=len(scored),groups=len({p["group"] for p in scored}),events=len(events),budgets=budgets,
                   passes=all(n>=40 for budget in budgets.values() for n in budget.values()))
    return support,scored,pools,full


def log_prob(p, tables, label, audit):
    return log2(float(prior.probability(p["left"],p["right"],tables[p["fold"]],label,p["role"],audit)))


def partition(full_a,full_b,balanced_a,balanced_b):
    result = (full_b-full_a,balanced_b-balanced_a,full_b-balanced_b,balanced_a-full_a)
    assert abs(result[0]-fsum(result[1:])) < 1e-10
    return result


def evaluate_view(view, prepared, archived, audit, index):
    support,pairs,pools,full = prepared
    group_n = Counter(p["group"] for p in pairs)
    groups = sorted(group_n)
    full_logs = defaultdict(lambda: [[],[]])
    for p in pairs:
        table = full[p["fold"]]
        g = p["group"]
        for i,(label,field) in enumerate((("A","other_p"),("B","own_p"))):
            prob = prior.probability(p["left"],p["right"],table,label,p["role"],audit)
            assert prob == F(p[field])
            full_logs[g][i].append(log2(float(prob)))
    full_means = {g:[fsum(x)/group_n[g] for x in full_logs[g]] for g in groups}
    all_replicates, estimates = [], []
    for replicate in range(REPLICATES):
        tables,seals = balanced_tables(pools,support["budgets"],view,replicate,audit)
        scores = defaultdict(lambda: [[],[]])
        for p in pairs:
            for i,label in enumerate(prior.LABELS):
                scores[p["group"]][i].append(log_prob(p,tables,label,audit))
        means = {g:[fsum(x)/group_n[g] for x in scores[g]] for g in groups}
        estimates.append(fsum(b-a for a,b in means.values())/len(groups))
        all_replicates.append(dict(sample_sha256=seals,group_means=means))
    per_group = {}
    for g in groups:
        a,b = (fsum(rep["group_means"][g][i] for rep in all_replicates)/REPLICATES for i in (0,1))
        per_group[g] = dict(zip(METRICS,partition(*full_means[g],a,b),strict=True))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m: sampler([dict(group=g,glyphs=1,gain_bits=per_group[g][m]) for g in groups],
                           1388000+index)["summary"] for m in METRICS}
    assert abs(summaries["full"]["mean"]-archived["summaries"]["B"]["non_qy"]["premium"]["mean"]) < 1e-10
    assert abs(summaries["balanced"]["mean"]-fsum(estimates)/REPLICATES) < 1e-10
    return dict(support=support,summaries=summaries,group_pairs=dict(group_n),groups=per_group,
                replicate_range=[min(estimates),max(estimates)],replicate_means=estimates,replicates=all_replicates)


def evaluate(data,audit):
    assert data["outcome"] == "DISCRIMINATING_SIGNAL" and data["decisions"]["cohort_premium"]["B"]
    prepared = {v:prepare(data["views"][v],audit) for v in base.VIEWS}
    if not all(p[0]["passes"] for p in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views={v:dict(support=p[0]) for v,p in prepared.items()})
    views = {v:evaluate_view(v,p,data["views"][v],audit,i) for i,(v,p) in enumerate(prepared.items())}
    scores = [d["summaries"]["balanced"] for d in views.values()]
    outcome = "UNRESOLVED"
    if all(s["mean"]>.02 and s["low"]>0 for s in scores):
        outcome = "RETAINED"
    elif all(s["mean"]<-.02 and s["high"]<0 for s in scores):
        outcome = "REVERSED"
    elif all(s["low"]>=-.02 and s["high"]<=.02 for s in scores):
        outcome = "SMALL"
    return dict(outcome=outcome,views=views)


def selfcheck(audit):
    data = [(i,1,"g",1,"A","SECOND","y","q") for i in range(10)]
    picks = select(data,3,"ZL_EVA",0,0,audit)
    assert picks == select(list(reversed(data)),3,"ZL_EVA",0,0,not audit)
    assert len({e[:2] for e in picks}) == 3 and count(picks)["A","SECOND","y","q"] == 3
    other = [(i+100,1,"h",2,"B","SECOND","o","q") for i in range(15)]
    pools = fit_pools(data+other+[(*data[0][:2],"z",0,*data[0][4:])],[0])
    assert len(pools[0]["A","SECOND"]) == 10 and len(pools[0]["B","SECOND"]) == 15
    tables,seals = balanced_tables(pools,{"0":dict(SECOND=10,INTERIOR=0,LAST=0)},"ZL_EVA",0,audit)
    assert tables[0] == Counter({("A","SECOND","y","q"):10,("B","SECOND","o","q"):10})
    assert len(seals["0"]) == 6
    assert partition(-2.,-1.,-2.,-1.5) == (1.,.5,.5,0.)


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p)==h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: equal counts, deterministic sample and exact contrast fixtures passed")
        return
    base.write(f"{OUT}/{phase}_started.json",dict(sources=allowed))
    start, consumed = time.monotonic(), []
    cap = 4*1024**2
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x",encoding="utf8") as journal:
            path, digest = next(iter(allowed.items()))
            journal.write(json.dumps(dict(path=path,digest=digest))+"\n")
            journal.flush()
            consumed.append(path)
            result = evaluate(json.loads(archive.read_once(path,digest,cap=cap)),audit)
        assert set(consumed)==set(allowed) and time.monotonic()-start < 90
        if audit:
            path = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {path:base.sha(path)}
            base.near(result,base.readgz(path),"equal junction donor budgets")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < cap
        base.write(output,result,True)
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"],
                       views={v:{k:d[k] for k in ("support","summaries","replicate_range") if k in d}
                              for v,d in result["views"].items()},
                       outputs={output:base.sha(output)}, sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(json.dumps(receipt,indent=2))
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
