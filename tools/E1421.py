"""Discriminate local q-count persistence from a permanent side state."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations, product
import json
from math import fsum, log2
from pathlib import Path
from random import Random
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1420 as previous

base, archive = previous.base, previous.archive
OUT = "results/E1421"
REG = "data/metadata/E1421_registration.json"
CAP = previous.CAP
METRICS = ("persist_side", "persist_shuffle", "side_reset", "persist_reset", "shuffle_reset")


def sources():
    seal = base.load("data/metadata/E1420_exposure_and_closure.json")
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {p: seal[p]["outputs"] for p in ("producer", "auditor")}


def normalize(pair):
    a, b = pair
    assert min(a,b) > 0
    average = (a+b)/2
    return a/average, b/average


def mass(rows, numerator, audit):
    if not audit:
        return previous.run_mass(rows, numerator, False)
    stay = numerator/4
    plus, minus = 1., 1.
    for a, b in reversed(rows):
        pa, pb = a*plus, b*minus
        plus, minus = stay*pa+(1-stay)*pb, (1-stay)*pa+stay*pb
    return (plus+minus)/2


def interior_orders(n, token):
    interior = list(range(1, n-1))
    if len(interior) <= 4:
        yield from permutations(interior)
        return
    rng = Random(int.from_bytes(sha256(token.encode()).digest(), "big"))
    for _ in range(128):
        yield tuple(rng.sample(interior, len(interior)))


def shuffled_mass(rows, token, audit):
    if len(rows) <= 3:
        return mass(rows, 3, audit)
    values = [mass([rows[0], *(rows[i] for i in order), rows[-1]], 3, audit)
              for order in interior_orders(len(rows), token)]
    return fsum(values)/len(values)


def prepare(old):
    records = {r["source_index"]: r for r in old["records"]}
    factors = {i: normalize(r["count_factors"]) for i, r in records.items()}
    assert len(records) == old["support"]["lines"]
    sides = defaultdict(list)
    mobile = Counter()
    visited = set()
    for g, runs in old["runs"].items():
        for run in runs:
            ids = run["lines"]
            assert ids
            page = records[ids[0]]["page"]
            for i in ids:
                assert i not in visited and (records[i]["group"], records[i]["page"]) == (g,page)
                visited.add(i)
            sides[g,page].append(run)
            ratios = [factors[i][0]/factors[i][1] for i in ids[1:-1]]
            if len(ratios) >= 2 and max(ratios)-min(ratios) > max(ratios)*1e-12:
                mobile[g] += len(ids)-1
    assert visited == records.keys()
    links = {side: sum(len(r["lines"])-1 for r in runs) for side, runs in sides.items()}
    assert sum(links.values()) == old["support"]["links"]
    support = dict(lines=len(records), links=sum(links.values()), scored_sides=sum(n > 0 for n in links.values()),
                   mobile_links=mobile.total(), mobile_groups=len(mobile),
                   passes=mobile.total() >= 40 and len(mobile) >= 10)
    return dict(support=support, records=list(records.values())), factors, sides, links


def score(data, factors, sides, links, view, audit, seed):
    summaries, rows = {}, []
    groups = defaultdict(list)
    for (g, page), runs in sorted(sides.items()):
        n = links[g,page]
        row = dict(group=g, page=page, links=n, runs=[r["lines"] for r in runs])
        rows.append(row)
        if not n:
            continue
        side_factors = []
        persist, order = [], []
        for run in runs:
            ids = run["lines"]
            pair = [factors[i] for i in ids]
            side_factors.extend(pair)
            if len(ids) <= 1:
                continue
            p, z, s = [mass(pair, a, audit) for a in (3,2,1)]
            assert abs(z-1) < 1e-10
            replay = [log2(p/z), log2(s/z), log2(p/s)]
            base.near(replay, run["gains"], "frozen persistence gains")
            persist.append(log2(p))
            token = f"{view}:{g}:{page}:{','.join(map(str,ids))}"
            order.append(log2(shuffled_mass(pair, token, audit)))
        a, b = fsum(persist), fsum(order)
        c = log2(mass(side_factors, 4, audit))
        values = [a-c, a-b, c, a, b]
        row["gains"] = values
        groups[g].append((n, values))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    for i, m in enumerate(METRICS):
        ledger = []
        for g, entries in sorted(groups.items()):
            n = sum(k for k, _ in entries)
            gain = fsum(v[i] for _, v in entries)
            ledger.append(dict(group=g, glyphs=n, gain_bits=0. if abs(gain) <= n*1e-12 else gain))
        summaries[m] = sampler(ledger, seed)["summary"]
    return data | dict(sides=rows, summaries=summaries)


def decision(stats):
    if all(s[k]["mean"] > .005 and s[k]["low"] > 0 for s in stats for k in ("persist_side","persist_shuffle")):
        return "LOCAL_GAIN"
    if all(s["side_reset"]["mean"] > .005 and s["side_reset"]["low"] > 0
           and s["persist_side"]["mean"] < -.005 and s["persist_side"]["high"] < 0 for s in stats):
        return "SIDE_GAIN"
    return "UNRESOLVED"


def evaluate(read, phase, audit):
    old = read(f"results/E1420/{phase}.json.gz")
    assert old["outcome"] == "PERSIST_GAIN"
    prepared = {v: prepare(old["views"][v]) for v in base.VIEWS}
    if not all(p[0]["support"]["passes"] for p in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views={v: p[0] for v, p in prepared.items()})
    views = {v: score(*p, v, audit, 1421000+i) for i, (v,p) in enumerate(prepared.items())}
    for v, d in views.items():
        frozen = old["views"][v]["summaries"]["persist_reset"]["mean"]
        assert abs(d["summaries"]["persist_reset"]["mean"]-frozen) < 1e-10
    return dict(outcome=decision([v["summaries"] for v in views.values()]), views=views)


def selfcheck(audit):
    raw = [(1/3,2/3), (1/4,3/4), (.8,.2), (.4,.6)]
    outcomes = list(product((0,1), repeat=4))
    for numerator in (2, 3, 4):
        probs = [mass([p if q else p[::-1] for p,q in zip(raw, f, strict=True)], numerator, audit) for f in outcomes]
        assert abs(fsum(probs)-1) < 1e-12
        assert all(abs(fsum(p for f,p in zip(outcomes,probs,strict=True) if f[i])-.5) < 1e-12 for i in range(4))
    permanent = (raw[0][0]*raw[1][0]*raw[2][0]*raw[3][0]+raw[0][1]*raw[1][1]*raw[2][1]*raw[3][1])/2
    assert abs(mass(raw,4,audit)-permanent) < 1e-12
    other = [raw[0],raw[2],raw[1],raw[3]]
    assert abs(shuffled_mass(raw,"fixture",audit)-(mass(raw,3,audit)+mass(other,3,audit))/2) < 1e-12
    assert abs(shuffled_mass(raw[:3],"fixture",audit)-mass(raw[:3],3,audit)) < 1e-12
    draws = list(interior_orders(9,"fixture"))
    assert len(draws) == 128 and all(set(o) == set(range(1,8)) for o in draws)


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: side mass, normalization and fixed endpoints verified")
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
            base.near(result, base.readgz(p), "q count persistence scale")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output, result, True)
        summaries = {v: {k: d[k] for k in ("support", "summaries") if k in d}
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
