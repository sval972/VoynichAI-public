"""Compare persistent and alternating line states with matched q marginals."""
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
from tools import E1416 as prior

base, archive = prior.base, prior.archive
OUT = "results/E1417"
REG = "data/metadata/E1417_registration.json"
CAP = prior.CAP
METRICS = ("shared_iid", "alternating_iid", "shared_alternating")


def sources():
    seal = base.load("data/metadata/E1416_exposure_and_closure.json")
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {p: prior.prior.sources() | seal[p]["outputs"] for p in ("producer", "auditor")}


def sequence(probs, flags, mode, audit):
    shifts = [p*(1-p)/2 for p in probs]
    if mode == "alternating":
        shifts = [d*(-1)**i for i, d in enumerate(shifts)]
    elif mode == "iid":
        shifts = [0]*len(probs)
    emissions = [(p if q else 1-p, d if q else -d)
                 for p, d, q in zip(probs, shifts, flags, strict=True)]
    if audit:
        posterior = Fraction(1, 2)
        mass = Fraction(1)
        for p, d in emissions:
            predicted = posterior*(p+d)+(1-posterior)*(p-d)
            mass *= predicted
            posterior = posterior*(p+d)/predicted
    else:
        mass = (prod(p+d for p, d in emissions)+prod(p-d for p, d in emissions))/2
    assert 0 < mass <= 1
    return mass


def count_variances(probs):
    iid = sum(p*(1-p) for p in probs)
    shifts = [p*(1-p)/2 for p in probs]
    correction = sum(d*d for d in shifts)
    shared = iid+sum(shifts)**2-correction
    alternating = iid+sum(d*(-1)**i for i, d in enumerate(shifts))**2-correction
    return [float(x) for x in (iid, shared, alternating)]


def prepare(frame, old, audit):
    data, events = prior.prepare(frame)
    old_rows = {r["source_index"]: r for r in old["records"]}
    assert len(old_rows) == len(data["records"])
    for r in data["records"]:
        assert r == {k: v for k, v in old_rows[r["source_index"]].items() if k != "scores"}
    assert len(events) == old["support"]["targets"]
    fitted = prior.tables(events, audit)
    by_line = defaultdict(list)
    for r, index, cell, cues, q in events:
        p = prior.probabilities(fitted[r["fold"]], cell, cues, True, audit)[0]
        by_line[r["source_index"]].append((index, p, q))
    mobile = [r for r in data["records"] if len(by_line.get(r["source_index"], [])) >= 2]
    groups = {r["group"] for r in mobile}
    positives = {r["source_index"]: sum(q for _, _, q in by_line[r["source_index"]]) for r in mobile}
    positive_groups = {r["group"] for r in mobile if positives[r["source_index"]]}
    support = dict(lines=len(data["records"]), targets=len(events), multi_lines=len(mobile),
                   multi_groups=len(groups), multi_q=sum(positives.values()), q_groups=len(positive_groups),
                   passes=len(mobile) >= 150 and len(groups) >= 20
                   and sum(positives.values()) >= 50 and len(positive_groups) >= 10)
    return data | dict(support=support), by_line


def score(data, by_line, audit, seed):
    groups = defaultdict(list)
    variances = []
    for row in data["records"]:
        slots = by_line.get(row["source_index"])
        if not slots:
            continue
        indices, probs, flags = zip(*slots, strict=True)
        assert list(indices) == sorted(set(indices))
        masses = [sequence(probs, flags, m, audit) for m in ("iid", "shared", "alternating")]
        iid, shared, alternating = masses
        gains = [prior.prior.log_ratio(a, b, audit) for a, b in ((shared,iid), (alternating,iid), (shared,alternating))]
        assert abs(gains[0]-gains[1]-gains[2]) < 1e-12
        variance = count_variances(probs)
        row.update(gains=gains, variance=variance)
        variances.append(variance)
        groups[row["group"]].append((len(slots), gains))
    assert sum(n for rows in groups.values() for n, _ in rows) == data["support"]["targets"]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i, name in enumerate(METRICS):
        ledger = []
        for group, rows in sorted(groups.items()):
            targets = sum(n for n, _ in rows)
            gain = fsum(values[i] for _, values in rows)
            gain = 0. if abs(gain) <= targets*1e-12 else gain
            ledger.append(dict(group=group, glyphs=targets, gain_bits=gain))
        summaries[name] = sampler(ledger, seed)["summary"]
    average = [fsum(row[i] for row in variances)/len(variances) for i in range(3)]
    return data | dict(summaries=summaries, average_count_variance=average)


def decision(stats):
    if all(s[m]["mean"] > .005 and s[m]["low"] > 0 for s in stats for m in ("shared_iid","shared_alternating")):
        return "SHARED_GAIN"
    if all(s["alternating_iid"]["mean"] > .005 and s["alternating_iid"]["low"] > 0
           and s["shared_alternating"]["mean"] < -.005 and s["shared_alternating"]["high"] < 0 for s in stats):
        return "ALTERNATING_GAIN"
    if all(s["shared_iid"]["low"] >= -.005 and s["shared_iid"]["high"] <= .005 for s in stats):
        return "SMALL_SHARED_GAP"
    return "UNRESOLVED"


def evaluate(read, phase, audit):
    old = read(f"results/E1416/{phase}.json.gz")
    assert old["outcome"] == "UNRESOLVED"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(prior.prior.corpus.frame_path(v))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        prepared[v] = prepare(frame, old["views"][v], audit)
    if not all(d["support"]["passes"] for d, _ in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views={v: d for v, (d, _) in prepared.items()})
    views = {v: score(d, by_line, audit, 1417000+i) for i, (v, (d, by_line)) in enumerate(prepared.items())}
    return dict(outcome=decision([v["summaries"] for v in views.values()]), views=views)


def selfcheck(audit):
    prior.selfcheck(audit)
    probs = [Fraction(1, 3), Fraction(2, 5), Fraction(1, 7)] if audit else [1/3, 2/5, 1/7]
    flags = list(product((False, True), repeat=3))
    for j, m in enumerate(("iid", "shared", "alternating")):
        mass = [sequence(probs, q, m, audit) for q in flags]
        assert abs(float(sum(mass))-1) < 1e-12
        for i, p in enumerate(probs):
            assert abs(float(sum(n for q, n in zip(flags, mass, strict=True) if q[i])-p)) < 1e-12
        variance = sum(n*(sum(q)-sum(probs))**2 for q, n in zip(flags, mass, strict=True))
        assert abs(float(variance)-count_variances(probs)[j]) < 1e-12


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: line normalization, matched marginals and count variance verified")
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
            base.near(result, base.readgz(p), "matched q line states")
        output = f"{OUT}/{phase}.json.gz"
        assert len(json.dumps(result)) < CAP
        base.write(output, result, True)
        summaries = {v: {k: d[k] for k in ("support", "summaries", "average_count_variance") if k in d}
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
