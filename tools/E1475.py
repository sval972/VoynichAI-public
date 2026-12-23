"""Transfer preceding-sign stopping offsets with target margin calibration."""
import gzip
import json
from collections import defaultdict, deque
from math import fsum, log2
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1474 as prior

base, archive, encode = prior.base, prior.archive, prior.encode
stop = prior.prior.prior
OUT = "results/E1475"
REG = "data/metadata/E1475_registration.json"
CLOSURE = "data/metadata/E1474_exposure_and_closure.json"
CAP = prior.CAP
INDEX = prior.prior.INDEX
METRICS = ("cross_base", "own_base", "own_cross")


def sources():
    closure = base.load(CLOSURE)
    assert closure["remaining_passes"] == 0 and closure["auditor"]["status"] == "AUDIT_PASS"
    return {phase: stop.sources()[phase] | closure[phase]["outputs"] for phase in ("producer", "auditor")}


def offsets(matrix, anchor, audit):
    graph = defaultdict(list)
    edges = []
    for column in matrix.T:
        present = np.flatnonzero(column > 0)
        if not len(present):
            continue
        values = column[present]
        odds = np.log(values)-np.log1p(-values)
        root = present[0]
        for i, delta in zip(present[1:], odds[1:]-odds[0], strict=True):
            graph[root].append((i, delta))
            graph[i].append((root, -delta))
            edges.append((root, i, delta))
    result = np.full(matrix.shape[0], np.nan)
    if not np.any(matrix[anchor] > 0):
        return result
    result[anchor] = 0.0
    queue = deque([anchor])
    while queue:
        i = queue.popleft()
        for j, delta in graph[i]:
            if np.isnan(result[j]):
                result[j] = result[i]+delta
                queue.append(j)
    if audit:
        columns = {i: j for j, i in enumerate(i for i in np.flatnonzero(np.isfinite(result)) if i != anchor)}
        system, targets = [], []
        for i, j, delta in edges:
            if np.isnan(result[i]):
                continue
            row = np.zeros(len(columns))
            if i != anchor:
                row[columns[i]] = -1
            if j != anchor:
                row[columns[j]] = 1
            system.append(row)
            targets.append(delta)
        if columns:
            values, _, rank, _ = np.linalg.lstsq(np.array(system), targets, rcond=None)
            assert rank == len(columns)
            for i, k in columns.items():
                result[i] = values[k]
    assert all(abs(result[j]-result[i]-d) < 1e-8 for i, j, d in edges if np.isfinite(result[i]))
    return result


def calibrate(exposure, stops, effect):
    mean = stops/exposure.sum()
    assert 0 < mean < 1
    center = np.log(mean)-np.log1p(-mean)
    lo, hi = center-effect.max(), center-effect.min()
    for _ in range(56):
        mid = (lo+hi)/2
        p = 1/(1+np.exp(-np.clip(mid+effect, -700, 700)))
        if exposure @ p < stops:
            lo = mid
        else:
            hi = mid
    p = 1/(1+np.exp(-np.clip((lo+hi)/2+effect, -700, 700)))
    error = abs(exposure @ p-stops)/exposure.sum()
    assert error < 1e-12
    return p, mean, float(error)


def fit(tables, audit):
    models = []
    for table in tables:
        matrices = prior.prior.smooth(table, audit)
        own, _ = prior.shared(matrices, audit)
        matrix = np.concatenate([own[k] for k in sorted(own)], axis=1)
        models.append((matrices, own, offsets(matrix, INDEX["o"], audit)))
    return models


def transfer(matrices, own, own_effect, other_effect):
    forecasts = {}
    errors = []
    for (role, age), table in matrices.items():
        for r in range(len(INDEX)):
            totals = table[:, r, :].sum(axis=1)
            p = np.flatnonzero(totals > 0)
            if not len(p) or not np.isfinite(own_effect[p]).all() or not np.isfinite(other_effect[p]).all():
                continue
            stops = table[:, r, 1].sum()
            own_check, baseline, error = calibrate(totals[p], stops, own_effect[p])
            cross, _, other_error = calibrate(totals[p], stops, other_effect[p])
            assert np.max(np.abs(own_check-own[role, age][p, r])) < 1e-8
            errors.extend((error, other_error))
            for i, x in zip(p, cross, strict=True):
                forecasts[role, age, r, i] = float(baseline), float(own[role, age][i, r]), float(x)
    return forecasts, max(errors, default=0.0)


def prepare(data, kept, tables, own_models, foreign_models, saved, audit):
    assert data["support"] == saved["support"]
    old = {}
    for row, other in zip(data["records"], saved["records"], strict=True):
        assert row == {k: v for k, v in other.items() if k != "gains"}
        old[row["source_index"]] = other
    fitted = [transfer(*model, peer[2]) for model, peer in zip(own_models, foreign_models, strict=True)]
    groups = defaultdict(list)
    targets = stops = 0
    cache = {}
    for row, active in kept:
        fold = row["fold"]
        values, replay = [], []
        old_own = own_models[fold][1]
        supported_stops = 0
        for cell, y in active:
            role, age, recent, preceding = cell
            r, p = INDEX[recent], INDEX[preceding]
            lookup = role, age, r, p
            key = fold, cell, y
            if key not in cache:
                one = float(stop.probabilities(tables[fold], cell, audit)[1])
                own = float(old_own[role, age][p, r])
                a, b = (one, own) if y else (1-one, 1-own)
                replay_gain = log2(b/a)
                props = fitted[fold][0].get(lookup)
                scores = None
                if props is not None:
                    a, b, c = props if y else [1-x for x in props]
                    scores = [log2(c/a), log2(b/a), log2(b/c)]
                cache[key] = replay_gain, scores
            gain, scores = cache[key]
            replay.append(gain)
            if scores is not None:
                supported_stops += y
                values.append(scores)
        base.near(fsum(replay), old[row["source_index"]]["gains"][0], "E1474 shared replay")
        row.update(common=len(values), common_stops=supported_stops)
        targets += len(values)
        stops += supported_stops
        if values:
            gains = list(map(fsum, zip(*values, strict=True)))
            row["gains"] = gains
            groups[row["group"]].append((len(values), gains))
    common = dict(targets=targets, groups=len(groups), stops=stops, continues=targets-stops)
    passes = targets >= 1000 and len(groups) >= 20 and min(stops, targets-stops) >= 100
    return data | dict(common=common, common_passes=passes, calibrated_pairs=sum(len(f[0]) for f in fitted),
                       max_margin_error=max(f[1] for f in fitted),
                       connected_signs=[int(np.isfinite(m[2]).sum()) for m in own_models]), groups


def score(data, groups, audit, seed):
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i, name in enumerate(METRICS):
        rows = []
        for group, values in sorted(groups.items()):
            n = sum(n for n, _ in values)
            gain = fsum(v[i] for _, v in values)
            rows.append(dict(group=group, glyphs=n, gain_bits=0.0 if abs(gain) <= n*1e-12 else gain))
        summaries[name] = sampler(rows, seed)["summary"]
    return data | dict(summaries=summaries)


def decision(stats):
    def wins(key):
        return all(s[key]["mean"] > .005 and s[key]["low"] > 0 for s in stats)
    if wins("cross_base") and all(-.005 <= s["own_cross"]["low"] and s["own_cross"]["high"] <= .005 for s in stats):
        return "TRANSFER_SUFFICIENT"
    if wins("own_base") and wins("own_cross"):
        return "OWN_ADVANTAGE"
    if wins("cross_base"):
        return "TRANSFER_GAIN"
    return "UNRESOLVED"


def evaluate(read, audit):
    phase = "auditor" if audit else "producer"
    saved = read(f"results/E1474/{phase}.json.gz")
    assert saved["outcome"] == "SHARED_SUFFICIENT"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    ready, models = {}, {}
    for view in base.VIEWS:
        frame = read(f"results/E1165/v1/{view}/frame.json.gz")
        base.validate_frame(frame, split, folds, base.ALPHABET)
        ready[view] = stop.readiness(frame, audit)
        models[view] = fit(ready[view][1], audit)
    prepared = {}
    for view, peer in (base.VIEWS, tuple(reversed(base.VIEWS))):
        data, tables, kept = ready[view]
        prepared[view] = prepare(data, kept, tables, models[view], models[peer], saved["views"][view], audit)
    if not all(d[0]["common_passes"] for d in prepared.values()):
        return dict(views={v: d[0] for v, d in prepared.items()}, outcome="UNASSESSABLE_SUPPORT")
    views = {v: score(*d, audit, 1475000+i) for i, (v, d) in enumerate(prepared.items())}
    return dict(views=views, outcome=decision([v["summaries"] for v in views.values()]))


def selfcheck(audit):
    matrix = np.array([[.2, .0, .0], [.5, .25, .0], [.0, .5, .0], [.0, .0, .6]])
    p = offsets(matrix, 0, audit)
    assert np.isnan(p[3]) and np.allclose(p[:3], [0, np.log(4), np.log(12)], atol=1e-12)
    exposure = np.array([2., 3., 7.])
    a, mean, _ = calibrate(exposure, 5., p[:3])
    b, _, _ = calibrate(exposure, 5., p[:3]+13.)
    assert abs(exposure@a-5.) < 1e-12 and np.allclose(a, b, atol=1e-12)
    assert mean == 5/12
    return stop.selfcheck(audit)


def main(audit, preflight):
    owned_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase]
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert reg["owned_archive_bytes"] == owned_bytes
    if preflight:
        print(f"{phase}: connected offsets and calibrated margins and {owned_bytes:,}-byte owned envelope passed")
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
            base.near(result, base.readgz(path), "cross-witness stopping transfer")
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
