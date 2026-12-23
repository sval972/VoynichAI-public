"""Attribute saved stopping gains to baseline calibration and sign offsets."""
from collections import defaultdict
from fractions import Fraction
import gzip
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1472 as prior

base, archive, encode = prior.base, prior.archive, prior.encode
OUT = "results/E1476"
REG = "data/metadata/E1476_registration.json"
CLOSURE = "data/metadata/E1474_exposure_and_closure.json"
CAP = prior.CAP
METRICS = ("cal_one", "shared_cal", "shared_one")


def sources():
    closure = base.load(CLOSURE)
    assert closure["remaining_passes"] == 0 and closure["auditor"]["status"] == "AUDIT_PASS"
    return {phase: prior.sources()[phase] | closure[phase]["outputs"] for phase in ("producer", "auditor")}


def calibrations(table, audit):
    visits, stops = table
    columns = defaultdict(list)
    for cell in visits:
        if len(cell) == 4:
            columns[cell[:3]].append(cell)
    result = {}
    for column, rows in columns.items():
        age, one, _ = prior.probabilities(table, rows[0], audit)
        n, y, k = visits[column], stops[column], len(rows)
        assert n == sum(visits[c] for c in rows) and y == sum(stops[c] for c in rows)
        if audit:
            masses = [(visits[c]+16, stops[c]+16*one) for c in rows]
            cal = sum(s for _, s in masses)/sum(t for t, _ in masses)
            shrinkage = Fraction(256*k, n+16+16*k)
            assert cal == (y+shrinkage*age)/(n+shrinkage)
        else:
            cal = (y+16*k*one)/(n+16*k)
        assert 0 < cal < 1
        result[column] = one, cal
    return result


def analyze(frame, saved, audit, seed):
    data, tables, kept = prior.readiness(frame, audit)
    assert data["passes"] and data["support"] == saved["support"]
    old = {}
    for row, earlier in zip(data["records"], saved["records"], strict=True):
        assert row == {k: v for k, v in earlier.items() if k != "gains"}
        old[row["source_index"]] = earlier
    fitted = [calibrations(t, audit) for t in tables]
    groups = defaultdict(list)
    cache = {}
    for row, events in kept:
        f = row["fold"]
        values = []
        for cell, y in events:
            key = f, cell[:3], y
            if key not in cache:
                a, b = fitted[f][cell[:3]]
                ratio = b/a if y else (1-b)/(1-a)
                cache[key] = log2(float(ratio))
            values.append(cache[key])
        calibration = fsum(values)
        shared = old[row["source_index"]]["gains"][0]
        offset = shared-calibration
        assert abs(calibration+offset-shared) < 1e-12
        scores = [calibration, offset, shared]
        row["gains"] = scores
        groups[row["group"]].append((len(events), scores))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i, key in enumerate(METRICS):
        sample = []
        for group, values in sorted(groups.items()):
            n = sum(n for n, _ in values)
            gain = fsum(v[i] for _, v in values)
            sample.append(dict(group=group, glyphs=n, gain_bits=0.0 if abs(gain) <= n*1e-12 else gain))
        summaries[key] = sampler(sample, seed)["summary"]
    base.near(summaries["shared_one"]["mean"], saved["summaries"]["shared_one"]["mean"], "E1474 mean replay")
    return data | dict(summaries=summaries, calibrated_columns=sum(map(len, fitted)))


def decision(stats):
    def wins(key):
        return all(s[key]["mean"] > .005 and s[key]["low"] > 0 for s in stats)
    if wins("cal_one") and all(-.005 <= s["shared_cal"]["low"] and s["shared_cal"]["high"] <= .005 for s in stats):
        return "CALIBRATION_DOMINANT"
    if wins("shared_cal"):
        return "OFFSET_GAIN"
    return "UNRESOLVED"


def evaluate(read, audit):
    phase = "auditor" if audit else "producer"
    old = read(f"results/E1474/{phase}.json.gz")
    assert old["outcome"] == "SHARED_SUFFICIENT"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, view in enumerate(base.VIEWS):
        frame = read(f"results/E1165/v1/{view}/frame.json.gz")
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[view] = analyze(frame, old["views"][view], audit, 1476000+i)
    return dict(views=views, outcome=decision([v["summaries"] for v in views.values()]))


def selfcheck(audit):
    age = "inner", 3
    column = (*age, "a")
    first, second = (*column, "b"), (*column, "c")
    n = {():50, age:20, column:10, first:8, second:2}
    y = {():22, age:10, column:7, first:5, second:2}
    one, cal = calibrations((n, y), audit)[column]
    assert cal > one and cal < .7
    assert abs(cal-(7+32*one)/42) < 1e-12
    peer = calibrations((n, y), not audit)[column]
    assert all(abs(a-b) < 1e-12 for a, b in zip((one, cal), peer, strict=True))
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
        print(f"{phase}: exact calibration accounting and {owned_bytes:,}-byte owned envelope passed")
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
            base.near(result, base.readgz(path), "stop gain attribution")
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
