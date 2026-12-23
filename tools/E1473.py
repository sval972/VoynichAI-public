"""Separate additive stopping effects from sign-pair interactions."""
from collections import Counter, defaultdict
import gzip
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1192 as scaling, E1472 as prior

base, archive, encode = prior.base, prior.archive, prior.encode
OUT = "results/E1473"
REG = "data/metadata/E1473_registration.json"
CLOSURE = "data/metadata/E1472_exposure_and_closure.json"
CAP = prior.CAP
INDEX = {sign: i for i, sign in enumerate(base.ALPHABET)}
SHAPE = (len(INDEX), len(INDEX), 2)
METRICS = ("add_one", "full_add", "full_one")


def sources():
    closure = base.load(CLOSURE)
    assert closure["remaining_passes"] == 0 and closure["auditor"]["status"] == "AUDIT_PASS"
    return {phase: prior.sources()[phase] | closure[phase]["outputs"] for phase in ("producer", "auditor")}


def smooth(table, audit):
    visits, stops = table
    matrices = {}
    for cell, n in visits.items():
        if len(cell) != 4:
            continue
        role, age, recent, preceding = cell
        _, one, two = prior.probabilities(table, cell, audit)
        p = float(stops[cell]+16*one)
        assert abs(p/(n+16)-float(two)) < 1e-14
        index = role, age
        if index not in matrices:
            matrices[index] = np.zeros(SHAPE)
        matrices[index][INDEX[preceding], INDEX[recent]] = [n+16-p, p]
    return matrices


def additive(table, audit):
    estimate = scaling.separable(table, audit)
    error = scaling.relative_margin_error(estimate, [table.sum(axis=i, keepdims=True) for i in range(3)])
    assert error <= scaling.TOL and np.array_equal(estimate > 0, table > 0)
    totals = estimate.sum(axis=2)
    p = np.divide(estimate[:, :, 1], totals, out=np.zeros_like(totals), where=totals > 0)
    return p, error


def analyze(frame, saved, audit, seed):
    data, tables, kept = prior.readiness(frame, audit)
    assert data["passes"] and data["support"] == saved["support"]
    old = {}
    for row, other in zip(data["records"], saved["records"], strict=True):
        assert row == {k: v for k, v in other.items() if k != "gains"}
        old[row["source_index"]] = other
    fitted, errors = [], []
    for table in tables:
        model = {}
        for key, counts in smooth(table, audit).items():
            model[key], error = additive(counts, audit)
            errors.append(error)
        fitted.append(model)
    groups = defaultdict(list)
    cache = {}
    for row, active in kept:
        fold = row["fold"]
        values = []
        for cell, y in active:
            key = fold, cell, y
            if key not in cache:
                _, one, full = map(float, prior.probabilities(tables[fold], cell, audit))
                role, age, r, p = cell
                add = float(fitted[fold][role, age][INDEX[p], INDEX[r]])
                assert 0 < add < 1
                o, a, f = (one, add, full) if y else (1-one, 1-add, 1-full)
                cache[key] = [log2(a/o), log2(f/a), log2(f/o)]
            values.append(cache[key])
        scores = list(map(fsum, zip(*values, strict=True)))
        base.near(scores[2], old[row["source_index"]]["gains"][2], "E1472 two-sign replay")
        row["gains"] = scores
        groups[row["group"]].append((len(active), scores))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i, name in enumerate(METRICS):
        sample = []
        for group, rows in sorted(groups.items()):
            n = sum(n for n, _ in rows)
            gain = fsum(scores[i] for _, scores in rows)
            sample.append(dict(group=group, glyphs=n, gain_bits=0.0 if abs(gain) <= n*1e-12 else gain))
        summaries[name] = sampler(sample, seed)["summary"]
    return data | dict(summaries=summaries, scaling_tables=len(errors), max_margin_error=max(errors))


def decision(stats):
    def wins(key, sign=1):
        return all(sign*s[key]["mean"] > .005 and sign*s[key]["low" if sign == 1 else "high"] > 0 for s in stats)
    if wins("full_add"):
        return "INTERACTION_ADVANTAGE"
    if wins("add_one"):
        if wins("full_add", -1):
            return "ADD_ADVANTAGE"
        if all(-.005 <= s["full_add"]["low"] and s["full_add"]["high"] <= .005 for s in stats):
            return "ADD_SUFFICIENT"
    return "UNRESOLVED"


def evaluate(read, audit):
    phase = "auditor" if audit else "producer"
    old = read(f"results/E1472/{phase}.json.gz")
    assert old["outcome"] == "TWO_ADVANTAGE"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(f"results/E1165/v1/{view}/frame.json.gz")
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, old["views"][view], audit, 1473000+i)
    return dict(views=views, outcome=decision([v["summaries"] for v in views.values()]))


def selfcheck(audit):
    joint = np.array([[[6., 3.], [8., 8.]], [[6., 6.], [7., 14.]]])
    p, _ = additive(joint, audit)
    assert np.allclose(p, joint[:, :, 1]/joint.sum(axis=2), atol=1e-12, rtol=0)
    interaction = np.array([[[18., 2.], [2., 18.]], [[2., 18.], [18., 2.]]])
    assert np.allclose(additive(interaction, audit)[0], .5, atol=1e-12, rtol=0)
    sparse = np.zeros((3, 3, 2))
    sparse[:2, :2] = joint
    sparse[2, 2] = [6, 2]
    values, _ = additive(sparse, audit)
    assert abs(values[2, 2]-.25) < 1e-12 and values[0, 2] == 0
    cell = ("inner", 3, "b", "a")
    visits = Counter({():10, cell[:2]:10, cell[:3]:10, cell:10})
    stops = Counter({():3, cell[:2]:3, cell[:3]:3, cell:3})
    matrix = smooth((visits, stops), audit)["inner", 3]
    assert abs(matrix[INDEX["a"],INDEX["b"]].sum()-26) < 1e-12
    return prior.selfcheck(audit)


def main(audit, preflight):
    owned_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase]
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert reg["owned_archive_bytes"] == owned_bytes
    if preflight:
        print(f"{phase}: matched stopping margins and interaction fixtures and {owned_bytes:,}-byte owned envelope passed")
        return
    base.write(f"{OUT}/{phase}_started.json", dict(sources=allowed))
    start, consumed = time.monotonic(), []
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x", encoding="utf8") as journal:
            def read(path):
                assert path in allowed and path not in consumed and time.monotonic()-start < 90
                journal.write(json.dumps(dict(path=path, digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path, allowed[path], cap=CAP))

            result = evaluate(read, audit)
        assert set(consumed) == set(allowed) and time.monotonic()-start < 90
        if audit:
            path = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {path: base.sha(path)}
            base.near(result, base.readgz(path), "stop pair interaction")
        output = f"{OUT}/{phase}.json.gz"
        raw = encode(result)
        assert len(raw) < CAP
        with (ROOT/output).open("xb") as handle:
            handle.write(gzip.compress(raw, mtime=0))
        views = {v: {k: val for k, val in d.items() if k != "records"} for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], views=views,
                       outputs={output: base.sha(output)}, archive_bytes=len(raw), sources_consumed=consumed,
                       seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
