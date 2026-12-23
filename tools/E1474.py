"""Test sharing one preceding-sign effect across stopping contexts."""
import gzip
import json
from collections import defaultdict
from math import fsum, log2
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1473 as prior

base, archive, encode = prior.base, prior.archive, prior.encode
OUT = "results/E1474"
REG = "data/metadata/E1474_registration.json"
CLOSURE = "data/metadata/E1473_exposure_and_closure.json"
CAP = prior.CAP
METRICS = ("shared_one", "local_shared", "local_one")


def sources():
    closure = base.load(CLOSURE)
    assert closure["remaining_passes"] == 0 and closure["auditor"]["status"] == "AUDIT_PASS"
    return {phase: prior.prior.sources()[phase] | closure[phase]["outputs"] for phase in ("producer", "auditor")}


def shared(matrices, audit):
    keys = sorted(matrices)
    if audit:
        columns = np.stack([matrices[k] for k in keys], axis=1)
        joined = columns.reshape(columns.shape[0], -1, 2)
    else:
        joined = np.concatenate([matrices[k] for k in keys], axis=1)
    fitted, error = prior.additive(joined, audit)
    return dict(zip(keys, np.split(fitted, len(keys), axis=1), strict=True)), error


def analyze(frame, saved, audit, seed):
    data, tables, kept = prior.prior.readiness(frame, audit)
    assert data["passes"] and data["support"] == saved["support"]
    old = {}
    for row, other in zip(data["records"], saved["records"], strict=True):
        assert row == {k: v for k, v in other.items() if k != "gains"}
        old[row["source_index"]] = other
    models, local_errors, shared_errors = [], [], []
    for table in tables:
        matrices = prior.smooth(table, audit)
        local = {}
        for key, counts in matrices.items():
            local[key], error = prior.additive(counts, audit)
            local_errors.append(error)
        pooled, error = shared(matrices, audit)
        shared_errors.append(error)
        models.append((local, pooled))
    assert len(local_errors) == saved["scaling_tables"]
    groups = defaultdict(list)
    cache = {}
    for row, active in kept:
        fold = row["fold"]
        values = []
        local, pooled = models[fold]
        for cell, y in active:
            key = fold, cell, y
            if key not in cache:
                one = float(prior.prior.probabilities(tables[fold], cell, audit)[1])
                role, age, recent, preceding = cell
                p, r = prior.INDEX[preceding], prior.INDEX[recent]
                loc = float(local[role, age][p, r])
                sha = float(pooled[role, age][p, r])
                assert all(0 < prob < 1 for prob in (one, loc, sha))
                a, b, c = (one, sha, loc) if y else (1-one, 1-sha, 1-loc)
                cache[key] = [log2(b/a), log2(c/b), log2(c/a)]
            values.append(cache[key])
        scores = list(map(fsum, zip(*values, strict=True)))
        base.near(scores[2], old[row["source_index"]]["gains"][0], "E1473 local replay")
        row["gains"] = scores
        groups[row["group"]].append((len(active), scores))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i, key in enumerate(METRICS):
        sample = []
        for group, values in sorted(groups.items()):
            n = sum(n for n, _ in values)
            gain = fsum(r[i] for _, r in values)
            sample.append(dict(group=group, glyphs=n, gain_bits=0.0 if abs(gain) <= n*1e-12 else gain))
        summaries[key] = sampler(sample, seed)["summary"]
    return data | dict(summaries=summaries, local_tables=len(local_errors), shared_tables=len(shared_errors),
                       local_max_error=max(local_errors), shared_max_error=max(shared_errors))


def decision(stats):
    def wins(key, sign=1):
        return all(sign*s[key]["mean"] > .005 and sign*s[key]["low" if sign == 1 else "high"] > 0 for s in stats)
    if wins("local_shared") and wins("local_one"):
        return "LOCAL_ADVANTAGE"
    if wins("shared_one"):
        if wins("local_shared", -1):
            return "SHARED_ADVANTAGE"
        if all(-.005 <= s["local_shared"]["low"] and s["local_shared"]["high"] <= .005 for s in stats):
            return "SHARED_SUFFICIENT"
    return "UNRESOLVED"


def evaluate(read, audit):
    phase = "auditor" if audit else "producer"
    old = read(f"results/E1473/{phase}.json.gz")
    assert old["outcome"] == "ADD_SUFFICIENT"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(f"results/E1165/v1/{view}/frame.json.gz")
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, old["views"][view], audit, 1474000+i)
    return dict(views=views, outcome=decision([v["summaries"] for v in views.values()]))


def selfcheck(audit):
    cells = np.array([[[6., 3.], [8., 8.]], [[6., 6.], [7., 14.]]])
    expected = cells[:, :, 1]/cells.sum(axis=2)
    pooled, _ = shared({("inner", 2): cells, ("inner", 3): 2*cells}, audit)
    assert all(np.allclose(a, expected, atol=1e-12, rtol=0) for a in pooled.values())
    pooled, _ = shared({("inner", 2): cells, ("inner", 3): cells[::-1]}, audit)
    assert np.max(np.abs(pooled["inner", 2]-expected)) > .01
    full = np.ones(prior.SHAPE)
    full[0, 0, :] = 0
    fitted, _ = shared({(role, age): full for role in ("first", "inner", "last") for age in range(2, 9)}, audit)
    assert len(fitted) == 21
    for p in fitted.values():
        assert p[0, 0] == 0 and np.max(np.abs(p[1:]-0.5)) < 1e-12
    return prior.prior.selfcheck(audit)


def main(audit, preflight):
    owned_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase]
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert reg["owned_archive_bytes"] == owned_bytes
    if preflight:
        print(f"{phase}: shared stopping margins and full-shape fixtures and {owned_bytes:,}-byte owned envelope passed")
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
            base.near(result, base.readgz(path), "shared preceding sign comparison")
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
