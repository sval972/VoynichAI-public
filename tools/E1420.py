"""Matched-marginal q-count forecasts across verified TRAIN line runs."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1419 as previous

base, archive, inputs = previous.base, previous.archive, previous.inputs
OUT = "results/E1420"
REG = "data/metadata/E1420_registration.json"
CAP = previous.CAP
METRICS = ("persist_reset", "switch_reset", "persist_switch")


def sources():
    seals = [base.load(f"data/metadata/E{n}_exposure_and_closure.json") for n in (1361, 1419)]
    assert all(s["closed"] and s["auditor"]["status"] == "AUDIT_PASS" for s in seals)
    return {p: inputs.sources() | seals[0][p]["outputs"] | seals[1][p]["outputs"]
            for p in ("producer", "auditor")}


def likelihoods(probs, k, audit):
    shifts = [p*(1-p)/2 for p in probs]
    return [previous.coefficient([p+sign*d for p, d in zip(probs, shifts, strict=True)], k, audit)
            for sign in (1, -1)]


def run_mass(rows, numerator, audit):
    stay = Fraction(numerator, 4) if audit else numerator/4
    if audit:
        plus, minus = Fraction(1), Fraction(1)
        for a, b in reversed(rows):
            pa, pb = a*plus, b*minus
            plus, minus = stay*pa+(1-stay)*pb, (1-stay)*pa+stay*pb
        return (plus+minus)/2
    plus, minus = .5, .5
    for a, b in rows:
        pa, pb = a*plus, b*minus
        plus, minus = stay*pa+(1-stay)*pb, (1-stay)*pa+stay*pb
    return plus+minus


def prepare(frame, old, geom, audit):
    projected = [{k: v for k, v in r.items() if k not in ("decomposition", "q_count")} for r in old["records"]]
    data, lines = previous.previous.prepare(frame, old | dict(records=projected), audit)
    assert data["support"] == old["support"] and data["support"]["passes"]
    frozen = {r["source_index"]: r for r in old["records"]}
    glyphs = {r["source_index"]: r["glyphs"] for r in frame}
    records, factors = {}, {}
    for row in data["records"]:
        sid = row["source_index"]
        slots = lines.get(sid, [])
        probs = [p for _, p, _ in slots]
        k = sum(q for _, _, q in slots)
        pair = likelihoods(probs, k, audit)
        if slots:
            old_row = frozen[sid]
            assert k == old_row["q_count"]
            iid = previous.coefficient(probs, k, audit)
            gain = inputs.log_ratio(sum(pair)/2, iid, audit)
            assert abs(gain-old_row["decomposition"]["shared"][1]) < 1e-9
        else:
            assert "decomposition" not in frozen[sid]
        row.update(q_count=k, count_factors=list(map(float, pair)), scored_slots=len(slots),
                   informative=abs(pair[0]-pair[1]) > max(pair)*1e-12)
        records[sid], factors[sid] = row, pair
    visited, runs = set(), {}
    links, informative = Counter(), Counter()
    for g, paths in sorted(geom["ledger"].items()):
        runs[g] = []
        for path in paths:
            ids = path["source_indices"]
            for sid, locus, extent in zip(ids, path["loci"], path["lengths"], strict=True):
                r = records[sid]
                assert sid not in visited and (r["locus"], r["group"], glyphs[sid]) == (locus, g, extent)
                visited.add(sid)
            runs[g].append(dict(lines=ids))
            links[g] += len(ids)-1
            informative[g] += sum(records[a]["informative"] and records[b]["informative"]
                                  for a, b in zip(ids, ids[1:]))
    assert dict(links) == geom["links"] and visited == records.keys()
    n_groups = sum(n > 0 for n in informative.values())
    support = dict(lines=len(records), targets=data["support"]["targets"], links=links.total(),
                   informative=informative.total(), informative_groups=n_groups,
                   passes=informative.total() >= 100 and n_groups >= 15)
    return dict(records=list(records.values()), runs=runs, support=support), factors, links


def score(data, factors, links, audit, seed):
    groups = defaultdict(list)
    for g, runs in data["runs"].items():
        for run in runs:
            rows = [factors[i] for i in run["lines"]]
            if len(rows) <= 1:
                continue
            a, b, c = [run_mass(rows, n, audit) for n in (3, 2, 1)]
            gains = [inputs.log_ratio(x, y, audit) for x, y in ((a,b), (c,b), (a,c))]
            assert abs(gains[0]-gains[1]-gains[2]) < 1e-11
            run["gains"] = gains
            groups[g].append(gains)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for i, m in enumerate(METRICS):
        ledger = []
        for g, rows in sorted(groups.items()):
            n, value = links[g], fsum(r[i] for r in rows)
            ledger.append(dict(group=g, glyphs=n, gain_bits=0. if abs(value) <= n*1e-12 else value))
        summaries[m] = sampler(ledger, seed)["summary"]
    return data | dict(summaries=summaries)


def decision(stats):
    if all(s[k]["mean"] > .005 and s[k]["low"] > 0 for s in stats for k in ("persist_reset","persist_switch")):
        return "PERSIST_GAIN"
    if all(s["switch_reset"]["mean"] > .005 and s["switch_reset"]["low"] > 0
           and s["persist_switch"]["mean"] < -.005 and s["persist_switch"]["high"] < 0 for s in stats):
        return "SWITCH_GAIN"
    if all(s[k]["low"] >= -.005 and s[k]["high"] <= .005 for s in stats for k in ("persist_reset","switch_reset")):
        return "SMALL_GAPS"
    return "UNRESOLVED"


def evaluate(read, phase, audit):
    old = read(f"results/E1419/{phase}.json.gz")
    geom = read(f"results/E1361/{phase}.json.gz")
    assert old["outcome"] == "UNRESOLVED"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(inputs.corpus.frame_path(v))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        prepared[v] = prepare(frame, old["views"][v], geom["views"][v], audit)
    if not all(p[0]["support"]["passes"] for p in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views={v: p[0] for v, p in prepared.items()})
    views = {v: score(*p, audit, 1420000+i) for i, (v, p) in enumerate(prepared.items())}
    return dict(outcome=decision([v["summaries"] for v in views.values()]), views=views)


def selfcheck(audit):
    cases = [(Fraction(1, 4), Fraction(3, 4)), (Fraction(3, 5), Fraction(2, 5))]
    if not audit:
        cases = [tuple(map(float, a)) for a in cases]
    empty = likelihoods([], 0, audit)
    assert empty == [1, 1]
    vectors = list(product((0, 1), repeat=3))
    for n in (1, 2, 3):
        masses = [run_mass([cases[0][::(-1 if v[0] else 1)], cases[1][::(-1 if v[1] else 1)],
                            cases[0][::(-1 if v[2] else 1)]], n, audit) for v in vectors]
        assert abs(float(sum(masses))-1) < 1e-12
        for i in range(3):
            assert abs(float(sum(m for v, m in zip(vectors, masses, strict=True) if v[i]))-.5) < 1e-12
    assert abs(float(run_mass([cases[0], empty, cases[0]], 2, audit))-.25) < 1e-12
    assert run_mass([cases[0], empty, cases[0]], 3, audit) > run_mass([cases[0], empty, cases[0]], 2, audit)


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: stationary marginals, count normalization and empty lines verified")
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
            base.near(result, base.readgz(p), "q count state persistence")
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
