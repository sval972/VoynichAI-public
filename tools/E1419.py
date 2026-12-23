"""Attribute frozen q-state log scores to counts and conditional positions."""
from collections import defaultdict
from fractions import Fraction
from itertools import product
import json
from math import fsum, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1411 as inputs, E1417 as previous

base, archive = previous.base, previous.archive
OUT = "results/E1419"
REG = "data/metadata/E1419_registration.json"
CAP = previous.CAP
MODES = ("shared", "alternating")
COMPONENTS = ("joint", "count", "arrangement", "count_minus_arrangement")


def sources():
    seal = base.load("data/metadata/E1417_exposure_and_closure.json")
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {p: inputs.sources() | seal[p]["outputs"] for p in ("producer", "auditor")}


def coefficient(probs, k, audit):
    if audit:
        poly = [1]
        for p in probs:
            zero, one = p.denominator-p.numerator, p.numerator
            poly = [zero*a+one*b for a, b in zip([*poly, 0], [0, *poly], strict=True)][:k+1]
        return Fraction(poly[k], prod(p.denominator for p in probs))
    mass = [1.] + [0.]*k
    for p in probs:
        for count in range(k, 0, -1):
            mass[count] = mass[count]*(1-p)+mass[count-1]*p
        mass[0] *= 1-p
    return mass[k]


def count_probability(probs, k, mode, audit):
    if mode == "iid":
        return coefficient(probs, k, audit)
    offsets = [p*(1-p)/2 for p in probs]
    if mode == "alternating":
        offsets = [d*(-1)**i for i, d in enumerate(offsets)]
    laws = [[p+s*d for p, d in zip(probs, offsets, strict=True)] for s in (1, -1)]
    return sum(coefficient(q, k, audit) for q in laws)/2


def decomposition(probs, flags, audit):
    k = sum(flags)
    b = previous.sequence(probs, flags, "iid", audit)
    b_count = count_probability(probs, k, "iid", audit)
    result = {}
    for mode in MODES:
        joint = previous.sequence(probs, flags, mode, audit)
        count = count_probability(probs, k, mode, audit)
        j = inputs.log_ratio(joint, b, audit)
        c = inputs.log_ratio(count, b_count, audit)
        a = inputs.log_ratio(joint/count, b/b_count, audit)
        assert abs(j-c-a) < 1e-11
        result[mode] = [j, c, a, c-a]
    return result


def score(data, lines, frozen, audit, seed):
    groups = defaultdict(list)
    for row in data["records"]:
        sid = row["source_index"]
        slots = lines.get(sid)
        if not slots:
            assert "gains" not in frozen[sid]
            continue
        _, probs, flags = zip(*slots, strict=True)
        gains = decomposition(probs, flags, audit)
        shared, alternating = (gains[m][0] for m in MODES)
        base.near([shared, alternating, shared-alternating], frozen[sid]["gains"], "frozen line scores")
        row.update(decomposition=gains, q_count=sum(flags))
        groups[row["group"]].append((len(slots), gains))
    assert sum(n for rows in groups.values() for n, _ in rows) == data["support"]["targets"]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {m: {} for m in MODES}
    for mode in MODES:
        for i, name in enumerate(COMPONENTS):
            ledger = []
            for group, rows in sorted(groups.items()):
                n = sum(k for k, _ in rows)
                g = fsum(values[mode][i] for _, values in rows)
                ledger.append(dict(group=group, glyphs=n, gain_bits=0. if abs(g) <= n*1e-12 else g))
            summaries[mode][name] = sampler(ledger, seed)["summary"]
        s = summaries[mode]
        assert abs(s["joint"]["mean"]-s["count"]["mean"]-s["arrangement"]["mean"]) < 1e-11
    return data | dict(summaries=summaries)


def decision(stats):
    if all(s[k]["mean"] > .001 and s[k]["low"] > 0 for s in stats for k in ("count","count_minus_arrangement")):
        return "COUNT_DOMINANT"
    if all(s["arrangement"]["mean"] > .001 and s["arrangement"]["low"] > 0
           and s["count_minus_arrangement"]["mean"] < -.001 and s["count_minus_arrangement"]["high"] < 0
           for s in stats):
        return "ARRANGEMENT_DOMINANT"
    return "UNRESOLVED"


def evaluate(read, phase, audit):
    old = read(f"results/E1417/{phase}.json.gz")
    assert old["outcome"] == "UNRESOLVED"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, v in enumerate(base.VIEWS):
        frame = read(inputs.corpus.frame_path(v))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        frozen = old["views"][v]
        projected = [{k: value for k, value in r.items() if k not in ("gains", "variance")} for r in frozen["records"]]
        data, lines = previous.prepare(frame, frozen | dict(records=projected), audit)
        assert data["support"] == frozen["support"] and data["support"]["passes"]
        views[v] = score(data, lines, {r["source_index"]: r for r in frozen["records"]}, audit, 1419000+i)
    return dict(outcome=decision([v["summaries"]["shared"] for v in views.values()]), views=views)


def selfcheck(audit):
    probs = [Fraction(1, 3), Fraction(2, 7), Fraction(4, 9)]
    if not audit:
        probs = list(map(float, probs))
    for mode in ("iid", *MODES):
        spectrum = [count_probability(probs, k, mode, audit) for k in range(4)]
        assert abs(float(sum(spectrum))-1) < 1e-12
        for k, expected in enumerate(spectrum):
            vectors = (f for f in product((0, 1), repeat=3) if sum(f) == k)
            actual = sum(previous.sequence(probs, f, mode, audit) for f in vectors)
            assert abs(float(actual-expected)) < 1e-12
    for flags in ((True, True, True), (False, False, False)):
        assert all(abs(g[2]) < 1e-12 for g in decomposition(probs, flags, audit).values())
    assert all(abs(x) < 1e-12 for g in decomposition(probs[:1], (True,), audit).values() for x in g)


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: count mass, unique placements and score additivity verified")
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
            base.near(result, base.readgz(p), "q-state score attribution")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output, result, True)
        summaries = {v: {k: d[k] for k in ("support", "summaries")} for v, d in result["views"].items()}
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
