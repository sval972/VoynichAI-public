"""Exact two-donor substitution reference at fixed line word inventory."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations
import json
from math import comb
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1411 as previous

base, archive = previous.base, previous.archive
OUT = "results/E1412"
REG = "data/metadata/E1412_registration.json"
CAP = previous.CAP


def sources():
    seal = base.load("data/metadata/E1411_exposure_and_closure.json")
    assert seal["closed"] and seal["auditor"]["status"] == "AUDIT_PASS"
    return {p: previous.sources() | seal[p]["outputs"] for p in ("producer", "auditor")}


def reference(words, audit):
    n = len(words)
    assert n >= 3 and len({len(w) for w in words}) == 1
    if audit:
        neighbors = defaultdict(list)
        for i, j in combinations(range(n), 2):
            if previous.substitution(words[i], words[j], True):
                neighbors[i].append(j)
                neighbors[j].append(i)
        pairs = sum(map(len, neighbors.values()))
        wedges = 2*sum(comb(len(ns), 2) for ns in neighbors.values())
    else:
        types = Counter(words)
        degrees = {w: sum(k for v, k in types.items() if previous.substitution(w, v, False))
                   for w in types}
        pairs = sum(types[w]*d for w, d in degrees.items())
        wedges = sum(types[w]*d*(d-1) for w, d in degrees.items())
    marginal = Fraction(pairs, n*(n-1))
    double = Fraction(wedges, n*(n-1)*(n-2))
    assert 0 <= double <= marginal <= 1
    return double, marginal


def prepare(frame, old, audit):
    original, _, _ = previous.prepare(frame, audit)
    assert original["support"] == old["support"]
    by_index = {r["source_index"]: r for r in old["records"]}
    assert len(by_index) == len(original["records"]) == len(frame)
    records, variable_groups = [], set()
    variable = 0
    for line, r in zip(frame, original["records"], strict=True):
        previous_row = by_index[line["source_index"]]
        assert r == {k: v for k, v in previous_row.items() if k != "scores"}
        row = {k: v for k, v in r.items() if k != "opportunities"}
        records.append(row)
        if "opportunities" not in r:
            continue
        interior = line["line"].split(" ")[2:-1]
        bins = defaultdict(list)
        for word in interior:
            bins[len(word)].append(word)
        references = {}
        for i, d, n, left, right in r["opportunities"]:
            if n not in references:
                references[n] = reference(bins[n], audit)
            both, marginal = references[n]
            row.setdefault("targets", []).append([i, d, n, left, right, str(both), str(marginal)])
            if 0 < both < 1:
                variable += 1
                variable_groups.add(row["group"])
    targets = sum(len(r.get("targets", [])) for r in records)
    assert targets == old["support"]["targets"]
    support = dict(lines=len(records), targets=targets, variable=variable, variable_groups=len(variable_groups),
                   passes=variable >= 20 and len(variable_groups) >= 8)
    return dict(records=records, support=support)


def score(data, audit, seed):
    groups = defaultdict(lambda: [0, 0, Fraction(), Fraction(), Fraction()])
    for row in data["records"]:
        for _, _, _, left, right, both, marginal in row.get("targets", []):
            counts = groups[row["group"]]
            counts[0] += 1
            counts[1] += int(left and right)
            counts[2] += Fraction(both)
            counts[3] += Fraction(int(left) + int(right), 2)
            counts[4] += Fraction(marginal)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {name: sampler([dict(group=g, glyphs=r[0], gain_bits=float(1000*(r[i]-r[i+1])))
                                for g, r in sorted(groups.items())], seed)["summary"]
                 for name, i in (("double", 1), ("marginal", 3))}
    totals = [sum(row[i] for row in groups.values()) for i in range(5)]
    assert totals[0] == data["support"]["targets"]
    return data | dict(summaries=summaries, totals=[str(n) for n in totals])


def decision(stats):
    if all(s["mean"] > 10 and s["low"] > 0 for s in stats):
        return "EXCESS"
    if all(s["mean"] < -10 and s["high"] < 0 for s in stats):
        return "DEFICIT"
    if all(s["low"] >= -10 and s["high"] <= 10 for s in stats):
        return "SMALL_RESIDUAL"
    return "UNRESOLVED"


def evaluate(read, phase, audit):
    old = read(f"results/E1411/{phase}.json.gz")
    assert old["outcome"] == "UNRESOLVED"
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    prepared = {}
    for v in base.VIEWS:
        frame = read(previous.corpus.frame_path(v))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        prepared[v] = prepare(frame, old["views"][v], audit)
    if not all(d["support"]["passes"] for d in prepared.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views=prepared)
    views = {v: score(d, audit, 1412000+i) for i, (v, d) in enumerate(prepared.items())}
    return dict(outcome=decision([v["summaries"]["double"] for v in views.values()]), views=views)


def selfcheck(audit):
    for words in (("aa", "ab", "aa", "bb"), ("aa", "aa", "aa"), ("aa", "ab", "ac")):
        assignments = list(permutations(words, 3))
        hits = [(sum(x != y for x, y in zip(l, w)) == 1,
                 sum(x != y for x, y in zip(r, w)) == 1) for w, l, r in assignments]
        joint = Fraction(sum(l and r for l, r in hits), len(hits))
        mean = Fraction(sum(int(l)+int(r) for l, r in hits), 2*len(hits))
        assert reference(words, audit) == (joint, mean)
    assert decision([dict(mean=12, low=2, high=22)]*2) == "EXCESS"
    assert decision([dict(mean=0, low=-9, high=9)]*2) == "SMALL_RESIDUAL"


def main(audit, preflight):
    selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: duplicate occurrences and exact joint probabilities verified")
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
            base.near(result, base.readgz(p), "fixed inventory double donors")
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
