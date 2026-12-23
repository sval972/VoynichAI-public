"""Measure line concentration at fixed folio-side c inventories."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
import json
from math import comb
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1409 as previous
from tools.E1402 import IDENTITY

base, archive = previous.base, previous.archive
OUT = "results/E1410"
REG = "data/metadata/E1410_registration.json"
CAP = previous.CAP
METRICS = ("all", "adjacent", "nonadjacent")


def sources():
    seal = base.load("data/metadata/E1409_exposure_and_closure.json")
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {p: seal[p]["outputs"] for p in ("producer", "auditor")}


def inventory(lines):
    size, present = Counter(), Counter()
    locations = defaultdict(set)
    for line, cells, flags in lines:
        size.update(cells)
        present.update(c for c, b in zip(cells, flags, strict=True) if b)
        for cell in set(cells):
            locations[cell].add(line)
    mobile = {c for c, ids in locations.items() if len(ids) >= 2 and 0 < present[c] < size[c]}
    return size, present, mobile


def line_reference(cells, size, present, mobile, audit):
    def evaluate(a, b, multiplicity):
        p = previous.joint((0, 1), (a, b), size, present, audit)
        return p*multiplicity, multiplicity*int(0 < p < 1 and (a in mobile or b in mobile))

    if audit:
        counts = Counter(cells)
        pairs = ((a, b, comb(counts[a], 2) if a == b else counts[a]*counts[b])
                 for a, b in combinations_with_replacement(counts, 2))
    else:
        pairs = ((a, b, 1) for a, b in combinations(cells, 2))
    terms = [evaluate(a, b, n) for a, b, n in pairs if n]
    mean = sum((p for p, _ in terms), Fraction())
    informative = sum(n for _, n in terms)
    adjacent = sum((evaluate(a, b, 1)[0] for a, b in zip(cells, cells[1:])), Fraction())
    assert 0 <= adjacent <= mean <= comb(len(cells), 2)
    return mean, adjacent, informative


def prepare(old, audit):
    sides = defaultdict(list)
    records = []
    for prior in old["records"]:
        row = {k: prior[k] for k in (*IDENTITY, "status", "label")}
        records.append(row)
        if prior["status"] != "ELIGIBLE":
            if "unsupported" in prior:
                row["unsupported"] = prior["unsupported"]
            continue
        ns, flags = prior["lengths"], prior["flags"]
        assert len(ns) == len(flags) and prior["edges"] == max(0, len(ns)-1)
        cells = [(n, i >= len(ns)//2) for i, n in enumerate(ns)]
        row.update(lengths=ns, flags=flags, pairs=comb(len(ns), 2))
        sides[row["group"], row["page"]].append((row, cells, flags))
    movable_sides, movable_groups = set(), set()
    informative = 0
    for (group, page), lines in sides.items():
        margins = inventory((row["source_index"], cells, flags) for row, cells, flags in lines)
        for row, cells, _ in lines:
            mean, adjacent, n = line_reference(cells, *margins, audit)
            row.update(expected=str(mean), expected_adjacent=str(adjacent), informative=n)
            if n:
                movable_sides.add((group, page))
                movable_groups.add(group)
                informative += n
    assert len(records) == old["support"]["lines"] == len({r["source_index"] for r in records})
    support = dict(lines=len(records), sides=len(sides), eligible=sum(map(len, sides.values())),
                   pairs=sum(r.get("pairs", 0) for r in records), informative=informative,
                   informative_sides=len(movable_sides), informative_groups=len(movable_groups),
                   passes=informative >= 1000 and len(movable_sides) >= 20 and len(movable_groups) >= 12)
    return dict(records=records, support=support)


def score(data, audit, seed):
    groups = defaultdict(lambda: [0, 0, 0, Fraction(), Fraction()])
    for row in data["records"]:
        if not row.get("pairs"):
            continue
        flags = row["flags"]
        observed = comb(sum(flags), 2)
        adjacent = sum(a and b for a, b in zip(flags, flags[1:]))
        row.update(observed=observed, observed_adjacent=adjacent)
        values = (row["pairs"], observed, adjacent, Fraction(row["expected"]), Fraction(row["expected_adjacent"]))
        for i, value in enumerate(values):
            groups[row["group"]][i] += value
    ledger = {}
    for g, (n, actual, adj, expected, expected_adj) in sorted(groups.items()):
        residual = actual-expected
        local = adj-expected_adj
        ledger[g] = dict(pairs=n, residuals=[str(x) for x in (residual, local, residual-local)])
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m: sampler([dict(group=g, glyphs=r["pairs"],
                                  gain_bits=float(1000*Fraction(r["residuals"][i])))
                             for g, r in ledger.items()], seed)["summary"]
                 for i, m in enumerate(METRICS)}
    assert abs(summaries["all"]["mean"]-summaries["adjacent"]["mean"]-summaries["nonadjacent"]["mean"]) < 1e-9
    sums = list(map(sum, zip(*groups.values(), strict=True)))
    totals = dict(pairs=sums[0], observed=sums[1], observed_adjacent=sums[2],
                  expected=str(sums[3]), expected_adjacent=str(sums[4]))
    return data | dict(summaries=summaries, totals=totals, group_scores=ledger)


def decision(stats):
    if all(s["mean"] > 10 and s["low"] > 0 for s in stats):
        return "CONCENTRATION"
    if all(s["mean"] < -10 and s["high"] < 0 for s in stats):
        return "DISPERSION"
    if all(s["low"] >= -10 and s["high"] <= 10 for s in stats):
        return "SMALL_RESIDUAL"
    return "UNRESOLVED"


def evaluate(read, phase, audit):
    old = read(f"results/E1409/{phase}.json.gz")
    assert old["outcome"] == "SMALL_RESIDUAL"
    prepared = {v: prepare(old["views"][v], audit) for v in base.VIEWS}
    if not all(d["support"]["passes"] for d in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views=prepared)
    views = {v: score(d, audit, 1410000+i) for i, (v, d) in enumerate(prepared.items())}
    return dict(outcome=decision([d["summaries"]["all"] for d in views.values()]), views=views)


def selfcheck(audit):
    cell_lines = [(0, (0, 0, 1), (1, 0, 1)), (1, (0, 1), (1, 0))]
    size, present, mobile = inventory(cell_lines)
    assert mobile == {0, 1}
    mean, adjacent, informative = line_reference(cell_lines[0][1], size, present, mobile, audit)
    pooled = (0, 0, 1, 0, 1)
    masks = [f for f in product((0, 1), repeat=5)
             if Counter(c for c, b in zip(pooled, f, strict=True) if b) == present]
    assert mean == Fraction(sum(comb(sum(f[:3]), 2) for f in masks), len(masks))
    assert adjacent == Fraction(sum(f[0]*f[1]+f[1]*f[2] for f in masks), len(masks))
    assert informative == 3
    assert not inventory(cell_lines[:1])[2]
    for m, expected in ((11, "CONCENTRATION"), (-11, "DISPERSION"), (0, "SMALL_RESIDUAL")):
        assert decision([dict(mean=m, low=m-1, high=m+1)]*2) == expected


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: exact allocation, mobility and component checks passed")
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
            base.near(result, base.readgz(p), "folio-side c concentration")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output, result, True)
        summaries = {v: {k: d[k] for k in ("support", "summaries", "totals") if k in d}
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
