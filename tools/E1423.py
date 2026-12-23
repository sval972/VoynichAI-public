"""Test cross-run side dependence while preserving complete run marginals."""
from collections import defaultdict
from itertools import product
import json
from math import fsum, log2, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1421 as earlier

base, archive = earlier.base, earlier.archive
OUT = "results/E1423"
REG = "data/metadata/E1423_registration.json"
CAP = earlier.CAP


def sources():
    seal = base.load("data/metadata/E1422_exposure_and_closure.json")
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {p: seal[p]["outputs"] for p in ("producer", "auditor")}


def run_conditional(rows, audit):
    ordered = rows[::-1] if audit else rows
    reset = prod((a+b)/2 for a, b in ordered)
    plus = prod(a for a, _ in ordered)
    minus = prod(b for _, b in ordered)
    return (reset+plus)/2, (reset+minus)/2


def side_mass(runs, audit):
    if not audit:
        return (prod(a for a, _ in runs)+prod(b for _, b in runs))/2
    posterior = .5
    mass = 1.
    for a, b in reversed(runs):
        p = posterior*a + (1-posterior)*b
        mass *= p
        posterior = posterior*a/p
    return mass


def prepare(old, audit):
    records = {r["source_index"]: r for r in old["records"]}
    assert len(records) == len(old["records"]) == old["support"]["lines"]
    factors = {i: earlier.normalize(r["count_factors"]) for i, r in records.items()}
    sides = defaultdict(list)
    visited = set()
    for group, paths in old["runs"].items():
        for path in paths:
            ids = path["lines"]
            page = records[ids[0]]["page"]
            for i in ids:
                assert i not in visited and (records[i]["group"], records[i]["page"]) == (group,page)
                visited.add(i)
            pair = run_conditional([factors[i] for i in ids], audit)
            gain = log2((pair[0]+pair[1])/2)
            if len(ids) > 1:
                assert abs(gain-path["gains"][2]) < 1e-10
            else:
                assert abs(gain) < 1e-12
            informative = abs(pair[0]-pair[1]) > max(pair)*1e-12
            sides[group,page].append(dict(lines=ids, pair=earlier.normalize(pair), informative=informative))
    assert visited == records.keys()
    rows = []
    active_groups = set()
    for (g, page), runs in sorted(sides.items()):
        links = sum(len(r["lines"])-1 for r in runs)
        active = bool(links) and sum(r["informative"] for r in runs) >= 2
        if active:
            active_groups.add(g)
        rows.append(dict(group=g, page=page, runs=runs, links=links, informative=active))
    assert sum(r["links"] for r in rows) == old["support"]["links"]
    n = sum(r["informative"] for r in rows)
    support = dict(lines=len(records), verified_links=sum(r["links"] for r in rows), sides=len(rows),
                   linked_sides=sum(r["links"] > 0 for r in rows), informative_sides=n,
                   informative_groups=len(active_groups),
                   additional_runs=sum(len(r["runs"])-1 for r in rows if r["links"]),
                   passes=n >= 25 and len(active_groups) >= 15)
    return dict(records=list(records.values()), sides=rows, support=support)


def score(data, audit, seed):
    groups = defaultdict(list)
    for row in data["sides"]:
        if not row["links"]:
            continue
        pair = [r["pair"] for r in row["runs"]]
        independent = prod((a+b)/2 for a, b in pair)
        assert abs(independent-1) < 1e-10
        row["gain"] = log2(side_mass(pair, audit)/independent)
        n = len(pair)-1
        if n:
            groups[row["group"]].append((n, row["gain"]))
        else:
            assert abs(row["gain"]) < 1e-12
    assert sum(n for rows in groups.values() for n, _ in rows) == data["support"]["additional_runs"]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    ledger = []
    for g, rows in sorted(groups.items()):
        n, gain = sum(k for k, _ in rows), fsum(v for _, v in rows)
        ledger.append(dict(group=g, glyphs=n, gain_bits=0. if abs(gain) <= n*1e-12 else gain))
    return data | dict(summary=sampler(ledger, seed)["summary"])


def decision(stats):
    if all(s["mean"] > .01 and s["low"] > 0 for s in stats):
        return "SIDE_GAIN"
    if all(s["mean"] < -.01 and s["high"] < 0 for s in stats):
        return "RUN_GAIN"
    if all(s["low"] >= -.01 and s["high"] <= .01 for s in stats):
        return "SMALL_GAP"
    return "UNRESOLVED"


def evaluate(read, phase, audit):
    old = read(f"results/E1422/{phase}.json.gz")
    assert old["outcome"] == "UNRESOLVED"
    views = {v: prepare(old["views"][v], audit) for v in base.VIEWS}
    if not all(d["support"]["passes"] for d in views.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views=views)
    views = {v: score(d, audit, 1423000+i) for i, (v, d) in enumerate(views.items())}
    return dict(outcome=decision([v["summary"] for v in views.values()]), views=views)


def selfcheck(audit):
    rows = [(1/3,2/3), (.1,.9), (.3,.7)]
    outcomes = list(product((0,1), repeat=3))
    split = [tuple(run_conditional([r[::-1] if v else r], audit) for r,v in zip(rows,q,strict=True))
             for q in outcomes]
    joint = [side_mass(runs, audit) for runs in split]
    assert abs(fsum(joint)-1) < 1e-12
    for i, row in enumerate(rows):
        assert abs(fsum(m for q,m in zip(outcomes,joint,strict=True) if q[i])-.5) < 1e-12
        assert abs(side_mass([run_conditional([row],audit)],audit)-.5) < 1e-12
    for flags in product((0,1), repeat=2):
        first = run_conditional([r[::-1] if q else r for r,q in zip(rows[:2],flags,strict=True)],audit)
        marginal = fsum(side_mass([first, run_conditional([rows[2][::-1] if q else rows[2]],audit)],audit)
                         for q in (0,1))
        assert abs(marginal-fsum(first)/2) < 1e-12
    two = [run_conditional(rows[:2],audit), run_conditional(rows[2:],audit)]
    assert abs(side_mass(two,audit)-prod((a+b)/2 for a,b in two)) > 1e-4
    assert abs(side_mass([*two,(1.,1.)],audit)-side_mass(two,audit)) < 1e-12


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: normalized side law and matched run marginals verified")
        return
    base.write(f"{OUT}/{phase}_started.json", dict(sources=allowed))
    start, consumed = time.monotonic(), []
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x", encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=path,digest=allowed[path])) + "\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path, allowed[path], cap=CAP))

            result = evaluate(read, phase, audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p: base.sha(p)}
            base.near(result, base.readgz(p), "cross-run q side state")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output, result, True)
        summaries = {v: {k: d[k] for k in ("support", "summary") if k in d}
                     for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"],
                       views=summaries, outputs={output: base.sha(output)},
                       sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
