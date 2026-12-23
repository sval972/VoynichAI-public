"""Test folio-side q-count dependence without using a run graph."""
from collections import defaultdict
from itertools import product
import json
from math import fsum, log2, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1421 as factors

base, archive = factors.base, factors.archive
OUT = "results/E1427"
REG = "data/metadata/E1427_registration.json"
CAP = factors.CAP


def shared_mass(rows, audit):
    if not audit:
        return (prod(a for a,_ in rows)+prod(b for _,b in rows))/2
    posterior = .5
    mass = 1.
    for a,b in reversed(rows):
        predicted = posterior*a+(1-posterior)*b
        mass *= predicted
        posterior = posterior*a/predicted
    return mass


def prepare(old):
    groups = defaultdict(lambda: defaultdict(list))
    ids = set()
    records = []
    for row in old["records"]:
        sid = row["source_index"]
        assert sid not in ids
        ids.add(sid)
        pair = factors.normalize(row["count_factors"])
        group,page = row["group"],row["page"]
        groups[group][page].append((sid,pair,row["informative"]))
        records.append({k:row[k] for k in ("source_index","locus","page","group","fold","informative")})
    assert len(ids) == old["support"]["lines"]
    side_active = {g:sum(sum(active for _,_,active in rows) >= 2 for rows in sides.values())
                   for g,sides in groups.items()}
    additional = sum(len(rows)-1 for sides in groups.values() for rows in sides.values())
    across = sum(sum(any(active for _,_,active in rows) for rows in sides.values()) >= 2 for sides in groups.values())
    n_active = sum(side_active.values())
    n_groups = sum(n > 0 for n in side_active.values())
    support = dict(lines=len(records),sides=sum(map(len,groups.values())),groups=len(groups),
                   additional_lines=additional,informative_sides=n_active,informative_groups=n_groups,
                   across_groups=across,group_passes=across >= 10,passes=n_active >= 20 and n_groups >= 15)
    return dict(records=records,support=support),groups


def score(data, groups, compare_groups, audit, seed):
    summary_names = ("side_reset","side_group") if compare_groups else ("side_reset",)
    ledger = {}
    for g,sides in sorted(groups.items()):
        additional = sum(len(rows)-1 for rows in sides.values())
        parts = {page:log2(shared_mass([p for _,p,_ in rows],audit)) for page,rows in sorted(sides.items())}
        side = fsum(parts.values())
        values = [side]
        if len(summary_names) == 2:
            whole = log2(shared_mass([p for rows in sides.values() for _,p,_ in rows],audit))
            values.append(side-whole)
        if not additional:
            assert abs(side) < 1e-12
        ledger[g] = dict(additional=additional,values=values,side_scores=parts)
    assert sum(r["additional"] for r in ledger.values()) == data["support"]["additional_lines"]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i,m in enumerate(summary_names):
        entries = []
        for g,row in ledger.items():
            n = row["additional"]
            if n:
                value = row["values"][i]
                entries.append(dict(group=g,glyphs=n,gain_bits=0. if abs(value) <= n*1e-12 else value))
        summaries[m] = sampler(entries,seed)["summary"]
    return data | dict(group_scores=ledger,summaries=summaries)


def evaluate(read,phase,audit):
    old = read(f"results/E1420/{phase}.json.gz")
    assert old["outcome"] == "PERSIST_GAIN"
    prepared = {v:prepare(old["views"][v]) for v in base.VIEWS}
    if not all(d["support"]["passes"] for d,_ in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT",views={v:d for v,(d,_) in prepared.items()})
    compare_groups = all(d["support"]["group_passes"] for d,_ in prepared.values())
    views = {v:score(d,g,compare_groups,audit,1427000+i) for i,(v,(d,g)) in enumerate(prepared.items())}
    stats = [d["summaries"] for d in views.values()]
    ready = all(s["side_reset"]["mean"] > .01 and s["side_reset"]["low"] > 0 for s in stats)
    scale = "UNRESOLVED"
    if all("side_group" in s for s in stats):
        if all(s["side_group"]["mean"] > .01 and s["side_group"]["low"] > 0 for s in stats):
            scale = "SIDE_GAIN"
        elif all(s["side_group"]["mean"] < -.01 and s["side_group"]["high"] < 0 for s in stats):
            scale = "GROUP_GAIN"
    return dict(outcome="SIDE_TRANSPORT_READY" if ready else "UNRESOLVED",scale=scale,views=views)


def selfcheck(audit):
    pairs = [(.2,.8),(.4,.6),(.7,.3)]
    assert abs(shared_mass(pairs[:1],audit)-.5) < 1e-12
    assert abs(shared_mass([*pairs,(1.,1.)],audit)-shared_mass(pairs,audit)) < 1e-12
    panel = [shared_mass([r[::-1] if flag else r for r,flag in zip(pairs,f,strict=True)],audit)
             for f in product((0,1),repeat=3)]
    assert abs(fsum(panel)-1) < 1e-12
    owned = [dict(source_index=i,locus=f"l{i}",group="g",page="a" if i < 2 else "b",fold=0,
                  count_factors=list(p),informative=True) for i,p in enumerate(pairs)]
    d,g = prepare(dict(records=owned,support=dict(lines=3)))
    assert d["support"]["additional_lines"] == 1 and d["support"]["across_groups"] == 1
    assert len(g["g"]["a"]) == 2 and len(g["g"]["b"]) == 1


def main(audit,preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == factors.sources()[phase] and all(base.sha(p) == h for p,h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: side partition, normalization and neutral lines verified")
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
            base.near(result,base.readgz(p),"geometry-free q side dependence")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output,result,True)
        summaries = {v:{k:d[k] for k in ("support","summaries") if k in d} for v,d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE",outcome=result["outcome"],
                       scale=result.get("scale"),views=summaries,outputs={output:base.sha(output)},
                       sources_consumed=consumed,seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json",receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']} scale={receipt['scale']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json",dict(error_type=type(error).__name__,error=str(error),
                   sources_consumed=consumed,remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv,"--preflight" in sys.argv)
