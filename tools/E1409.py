"""Exact conditional test of adjacent c-bearing TRAIN words."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
import json
from math import comb, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1408 as prior

base, archive = prior.base, prior.archive
OUT = "results/E1409"
REG = "data/metadata/E1409_registration.json"
CAP = prior.CAP


def joint(slots, cells, size, present, audit):
    requested = Counter(cells[i] for i in slots)
    if audit:
        return prod(Fraction(comb(present[c], k), comb(size[c], k)) for c, k in requested.items())
    return prod(Fraction(prod(present[c]-i for i in range(k)), prod(size[c]-i for i in range(k)))
                for c, k in requested.items())


def moments(cells, flags, audit):
    assert len(cells) == len(flags)
    size = Counter(cells)
    present = Counter(c for c, has_c in zip(cells, flags, strict=True) if has_c)
    edges = [frozenset((i, i+1)) for i in range(len(cells)-1)]
    mean = sum((joint(e, cells, size, present, audit) for e in edges), Fraction())
    if audit:
        second = sum(joint(a | b, cells, size, present, audit) for a, b in product(edges, repeat=2))
    else:
        second = mean + 2*sum(joint(a | b, cells, size, present, audit) for a, b in combinations(edges, 2))
    variance = second - mean**2
    assert variance >= 0
    return mean, variance


def prepare(old, lengths, audit):
    records = []
    by_index = {r["source_index"]: r for r in lengths["records"]}
    assert len(by_index) == len(old["records"]) == len(lengths["records"])
    assert by_index.keys() == {r["source_index"] for r in old["records"]}
    for r in old["records"]:
        identity = {k: r[k] for k in (*prior.original.matched.IDENTITY, "status", "label")}
        original = by_index[r["source_index"]]
        assert all(original[k] == v for k, v in identity.items())
        row = identity.copy()
        records.append(row)
        if "unsupported" in r:
            assert r["unsupported"] == original["unsupported"]
            row["unsupported"] = r["unsupported"]
        if r["status"] != "ELIGIBLE":
            assert "words" not in r
            continue
        lengths_all = original["lengths"]
        assert len(lengths_all) == original["words"]
        words = r.get("words", [])
        assert [i for i, *_ in words] == [i for i, n in enumerate(lengths_all) if n >= 2]
        flags = [False]*len(lengths_all)
        for i, length, c, d, *_ in words:
            assert length == lengths_all[i] and 0 <= c <= d == original["reductions"][i]
            flags[i] = c > 0
        ns = lengths_all[2:-1]
        flags = flags[2:-1]
        split = len(ns)//2
        cells = [(n, i >= split) for i, n in enumerate(ns)]
        mean, variance = moments(cells, flags, audit)
        row.update(lengths=ns, flags=flags, edges=max(0, len(ns)-1), expected=str(mean), variance=str(variance))
    assert len({r["source_index"] for r in records}) == len(records)
    mobile = [r for r in records if "variance" in r and Fraction(r["variance"]) > 0]
    groups = {r["group"] for r in mobile}
    info = dict(lines=len(records), eligible=sum(r["status"] == "ELIGIBLE" for r in records),
                edges=sum(r.get("edges", 0) for r in records), mobile_lines=len(mobile),
                mobile_groups=len(groups), mobile_line_edges=sum(r["edges"] for r in mobile),
                passes=len(mobile) >= 40 and len(groups) >= 12)
    return dict(records=records, support=info)


def score(data, audit, seed):
    groups = defaultdict(lambda: [0, 0, Fraction()])
    for row in data["records"]:
        if not row.get("edges"):
            continue
        flags = row["flags"]
        row["observed"] = sum(a and b for a, b in zip(flags, flags[1:]))
        g = groups[row["group"]]
        g[0] += row["edges"]
        g[1] += row["observed"]
        g[2] += Fraction(row["expected"])
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summary = sampler([dict(group=g, glyphs=n, gain_bits=float(1000*(observed-expected)))
                       for g, (n, observed, expected) in sorted(groups.items())], seed)["summary"]
    return data | dict(summary=summary,
                       totals=dict(edges=sum(r[0] for r in groups.values()),
                                   observed=sum(r[1] for r in groups.values()),
                                   expected=str(sum(r[2] for r in groups.values()))))


def decision(stats):
    if all(s["mean"] > 20 and s["low"] > 0 for s in stats):
        return "CLUSTER"
    if all(s["mean"] < -20 and s["high"] < 0 for s in stats):
        return "SEPARATION"
    if all(s["low"] >= -20 and s["high"] <= 20 for s in stats):
        return "SMALL_RESIDUAL"
    return "UNRESOLVED"


def evaluate(read, phase, audit):
    old = read(f"results/E1407/{phase}.json.gz")
    lengths = read(f"results/E1403/{phase}.json.gz")
    assert old["joint_drop"] and lengths["outcome"] == "COHORT_GAIN"
    prepared = {v: prepare(old["views"][v], lengths["views"][v], audit) for v in base.VIEWS}
    if not all(d["support"]["passes"] for d in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views=prepared)
    views = {v: score(d, audit, 1409000+i) for i, (v, d) in enumerate(prepared.items())}
    return dict(outcome=decision([v["summary"] for v in views.values()]), views=views)


def selfcheck(audit):
    for cells, flags in (([0, 0, 1, 0, 1], [1, 0, 1, 1, 0]),
                         ([0, 0, 0], [1, 1, 1]), ([0, 1, 1, 0], [0, 1, 0, 1]), ([], [])):
        targets = Counter(c for c, b in zip(cells, flags, strict=True) if b)
        observed = []
        for surrogate in product((0, 1), repeat=len(flags)):
            if Counter(c for c, b in zip(cells, surrogate, strict=True) if b) == targets:
                observed.append(sum(a*b for a, b in zip(surrogate, surrogate[1:])))
        mean = Fraction(sum(observed), len(observed))
        variance = sum((x-mean)**2 for x in observed)/len(observed)
        assert moments(cells, flags, audit) == (mean, variance)
    assert decision([dict(mean=21, low=1, high=41)]*2) == "CLUSTER"
    assert decision([dict(mean=-21, low=-41, high=-1)]*2) == "SEPARATION"
    assert decision([dict(mean=0, low=-5, high=5)]*2) == "SMALL_RESIDUAL"
    row = dict(source_index=1, locus="l", page="p", group="g", fold=0, status="ELIGIBLE", label="A")
    original = dict(records=[row | dict(words=6, lengths=[1, 1, 2, 1, 2, 1], reductions=[0, 0, 1, 0, 1, 0])])
    current = dict(records=[row | dict(words=[[2, 2, 1, 1, 0, 0], [4, 2, 1, 1, 0, 0]])])
    data = prepare(current, original, audit)
    assert data["records"][0]["flags"] == [True, False, True]
    assert data["support"]["edges"] == 2 and not data["support"]["passes"]


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == prior.sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: exact moments, overlapping edges and frozen decisions verified")
        return
    base.write(f"{OUT}/{phase}_started.json", dict(sources=allowed))
    start, consumed = time.monotonic(), []
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x", encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=path, digest=allowed[path])) + "\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path, allowed[path], cap=CAP))

            result = evaluate(read, phase, audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            p = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {p: base.sha(p)}
            base.near(result, base.readgz(p), "c-bearing adjacency")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output, result, True)
        summaries = {v: {k: d[k] for k in ("support", "summary", "totals") if k in d}
                     for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"],
                       views=summaries, outputs={output: base.sha(output)},
                       sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
