"""Exact placement laws for q openings at a supplied line count."""
from collections import defaultdict
from fractions import Fraction
from functools import cache
from itertools import product
import json
from math import fsum, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1411 as inputs, E1416 as baseline, E1417 as previous

base, archive = previous.base, previous.archive
OUT = "results/E1418"
REG = "data/metadata/E1418_registration.json"
CAP = previous.CAP
METRICS = ("attract_base", "avoid_base", "attract_avoid")


def forward(probs, k, factor):
    cells = {(0, 0): (1., 0.)}
    for p in probs:
        next_cells = defaultdict(lambda: (0., 0.))
        for (total, last), (mass, moment) in cells.items():
            for q in (0, 1):
                if total+q > k:
                    continue
                pair = last*q
                weight = (p if q else 1-p)*factor**pair
                key = total+q, q
                old_mass, old_moment = next_cells[key]
                next_cells[key] = old_mass+weight*mass, old_moment+weight*(moment+pair*mass)
        cells = next_cells
    return tuple(fsum(v[i] for key, v in cells.items() if key[0] == k) for i in (0, 1))


def backward(odds, k, factor):
    @cache
    def remaining(i, n, previous_q):
        if n == 0:
            return Fraction(1), Fraction()
        if n > len(odds)-i:
            return Fraction(), Fraction()
        z0, a0 = remaining(i+1, n, 0)
        z1, a1 = remaining(i+1, n-1, 1)
        w = odds[i]*factor**previous_q
        return z0+w*z1, a0+w*(a1+previous_q*z1)

    return remaining(0, k, 0)


def probabilities(probs, flags, audit):
    k = sum(flags)
    adjacent = sum(a and b for a, b in zip(flags, flags[1:]))
    factors = (Fraction(1), Fraction(2), Fraction(1, 2)) if audit else (1., 2., .5)
    if audit:
        odds = [p/(1-p) for p in probs]
        observed = prod(w for w, q in zip(odds, flags, strict=True) if q)
        coefficients = [backward(odds, k, factor) for factor in factors]
    else:
        observed = prod(p if q else 1-p for p, q in zip(probs, flags, strict=True))
        coefficients = [forward(probs, k, factor) for factor in factors]
    laws = [observed*factor**adjacent/z for (z, _), factor in zip(coefficients, factors, strict=True)]
    assert all(0 < p <= 1+1e-12 for p in laws)
    base_z, base_moment = coefficients[0]
    return laws, adjacent, base_moment/base_z


def prepare(frame, old, audit):
    data, lines = previous.prepare(frame, old, audit)
    active_groups = set()
    active = 0
    for row in data["records"]:
        slots = lines.get(row["source_index"], [])
        q_count = sum(q for _, _, q in slots)
        variable = 2 <= q_count < len(slots)
        row.update(scored_slots=len(slots), q_count=q_count, variable=variable)
        if variable:
            active += 1
            active_groups.add(row["group"])
    data["support"].update(variable_lines=active, variable_groups=len(active_groups),
                           passes=active >= 80 and len(active_groups) >= 12)
    return data, lines


def score(data, lines, audit, seed):
    groups = defaultdict(list)
    pairs = []
    for row in data["records"]:
        if not row["variable"]:
            continue
        _, probs, flags = zip(*lines[row["source_index"]], strict=True)
        (b, a, v), observed, expected = probabilities(probs, flags, audit)
        gains = [inputs.log_ratio(x, y, audit) for x, y in ((a,b), (v,b), (a,v))]
        assert abs(gains[0]-gains[1]-gains[2]) < 1e-12
        row.update(gains=gains, observed=observed, expected=float(expected))
        pairs.append((observed, float(expected)))
        groups[row["group"]].append(gains)
    assert len(pairs) == data["support"]["variable_lines"]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m: sampler([dict(group=g, glyphs=len(rows),
                                  gain_bits=baseline.group_total([r[i] for r in rows]))
                             for g, rows in sorted(groups.items())], seed)["summary"]
                 for i, m in enumerate(METRICS)}
    counts = dict(observed=sum(a for a, _ in pairs), expected=fsum(b for _, b in pairs))
    return data | dict(summaries=summaries, pair_totals=counts)


def decision(stats):
    if all(s[k]["mean"] > .02 and s[k]["low"] > 0 for s in stats for k in ("attract_base", "attract_avoid")):
        return "ATTRACT_GAIN"
    if all(s["avoid_base"]["mean"] > .02 and s["avoid_base"]["low"] > 0
           and s["attract_avoid"]["mean"] < -.02 and s["attract_avoid"]["high"] < 0 for s in stats):
        return "AVOID_GAIN"
    if all(s[k]["low"] >= -.02 and s[k]["high"] <= .02 for s in stats for k in ("attract_base", "avoid_base")):
        return "SMALL_LOCAL_GAPS"
    return "UNRESOLVED"


def evaluate(read, phase, audit):
    old = read(f"results/E1416/{phase}.json.gz")
    assert old["outcome"] == "UNRESOLVED"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(inputs.corpus.frame_path(v))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        prepared[v] = prepare(frame, old["views"][v], audit)
    if not all(d["support"]["passes"] for d, _ in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views={v: d for v, (d, _) in prepared.items()})
    views = {v: score(d, lines, audit, 1418000+i) for i, (v, (d, lines)) in enumerate(prepared.items())}
    return dict(outcome=decision([v["summaries"] for v in views.values()]), views=views)


def selfcheck(audit):
    probs = [Fraction(1, 3), Fraction(1, 4), Fraction(2, 3), Fraction(1, 5)]
    if not audit:
        probs = list(map(float, probs))
    shifted = [2*p/(1+p) for p in probs]
    for k in range(5):
        panel = [f for f in product((0, 1), repeat=4) if sum(f) == k]
        laws = []
        for flags in panel:
            old, observed, expected = probabilities(probs, flags, audit)
            new, _, _ = probabilities(shifted, flags, audit)
            assert all(abs(float(a-b)) < 1e-12 for a, b in zip(old, new, strict=True))
            laws.append((old, observed))
        assert all(abs(float(sum(p[i] for p, _ in laws))-1) < 1e-12 for i in range(3))
        assert abs(float(sum(p[0]*a for p, a in laws)-expected)) < 1e-12
        assert (len({a for _, a in laws}) > 1) == (2 <= k < 4)


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == previous.sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: exact normalizers, count support and odds-tilt invariance verified")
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
            base.near(result, base.readgz(p), "fixed q count placement")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output, result, True)
        summaries = {v: {k: d[k] for k in ("support", "summaries", "pair_totals") if k in d}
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
